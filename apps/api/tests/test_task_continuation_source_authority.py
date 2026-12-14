"""A resumed leaf retains the exact Mission sources at send and publication."""
import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import ModelBudgetRow, ModelRunCallRow
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_native_decisions import envelope
from test_native_task_text_delivery import checked, continued_task
from test_task_native_execution import native_task  # noqa: F401


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize("withdrawal", ["before-send", "before-publication"])
def test_continued_task_withdrawn_input_blocks_delivery(native_task, withdrawal):
    api, db, worker, wid, task_url, _, docs, model = native_task
    contract_url = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    revision = checked(api.get(contract_url), 200)["items"][0]
    source_id = revision["contract"]["source_refs"][0]["object_id"]
    artifact_url = f"/api/workspaces/{wid}/artifacts/{source_id}"
    root, child = continued_task(native_task)
    if withdrawal == "before-send":
        assert api.delete(artifact_url).status_code == 204
    sends = []

    def provider(*args, **kwargs):
        sends.append(True)
        if withdrawal == "before-publication":
            assert api.delete(artifact_url).status_code == 204
        result = answer(model)
        result["choices"][0]["message"]["content"] = envelope({
            "schema_version": 1, "kind": "final", "text_deliverable": "Synthetic draft from the reviewed source."})
        return result

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, child["run_id"], send=provider)
    sent = withdrawal == "before-publication"
    assert (outcome.state, len(sends)) == ("completed" if sent else "blocked", int(sent))
    state = checked(api.get(task_url + "/native-run"), 200)
    assert state["root_run_id"] == root["run_id"] and state["run_id"] == child["run_id"]
    assert state["response_sha256"] is None and not state["delivery_verified"]
    assert state["settlement_state"] == "settled" and state["blocker"] in {"TASK_NATIVE_CHANGED", "RESUME_REVIEW_REQUIRED"}
    sources = checked(api.get(docs + "/sources", params={"task_id": child["task_id"]}), 200)
    assert all(row["turn_id"] != child["turn_id"] for row in sources["items"])
    with db() as session:
        assert session.query(ModelRunCallRow).filter_by(run_id=root["run_id"]).count() == 0
        assert session.query(ModelRunCallRow).filter_by(run_id=child["run_id"]).count() == int(sent)
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
    repeated = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, child["run_id"],
                                         send=lambda *args, **kwargs: pytest.fail("A settled Run cannot send again"))
    assert repeated.state == "not_claimed"
