"""A new Mission can declare the exact output from a separate Task."""

from hashlib import sha256
from uuid import uuid4

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import MissionRow, ModelBudgetRow
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_mission_tasks import approve, new
from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment
from test_task_native_execution import native_task, start_task  # noqa: F401


def consumer_task(api, db, wid, source_task, original, reference):
    missions = f"/api/workspaces/{wid}/missions"
    objective = "Review the authorized published Task result."
    result = api.post(missions, json={"objective": objective})
    assert result.status_code == 201, result.text
    mid = result.json()["id"]
    with db.begin() as session:
        upstream = session.get(MissionRow, source_task["mission_id"])
        mission = session.get(MissionRow, mid)
        mission.state = "proposed"
        mission.proposal_json = upstream.proposal_json
        plan_sha = sha256(mission.proposal_json.encode()).hexdigest()
    prefix = f"{missions}/{mid}"
    approve(api, prefix + "/tasks")
    task = new(api, prefix + "/tasks", "verify-delivery", owner=source_task["owner_agent_id"])
    contract = {
        **original["contract"],
        "original_request": objective,
        "objective": objective,
        "source_refs": [reference],
    }
    draft = api.post(
        prefix + "/contracts",
        json={
            "request_id": str(uuid4()),
            "expected_revision": 0,
            "source_plan_sha256": plan_sha,
            "change_summary": "Review the exact upstream delivery.",
            "contract": contract,
        },
    )
    assert draft.status_code == 201, draft.text
    pin = {"expected_contract_sha256": draft.json()["contract_sha256"]}
    coverage = [{**item, "task_ids": [task["id"]]} for item in original["coverage"]]
    result = api.post(prefix + "/contracts/1/coverage", json={**pin, "items": coverage})
    assert result.status_code == 200, result.text
    result = api.post(prefix + "/contracts/1/approve", json=pin)
    assert result.status_code == 200, result.text
    path = prefix + "/tasks/" + task["id"]
    return path, api.get(path).json()


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize("withdraw", [False, True])
def test_cross_mission_document_input_keeps_its_live_origin(native_task, withdraw):
    api, db, worker, wid, path, task, documents, model = native_task
    _, admitted = start_task(api, db, wid, path + "/native-run", task)
    output = answer(model)
    settings = SecuritySettings()
    produced = dispatch_reserved_chat_run(
        worker, settings, wid, admitted["run_id"], send=lambda *a, **k: output
    )
    assert produced.state == "completed"
    content = output["choices"][0]["message"]["content"]
    made = api.post(
        documents,
        json=attachment(
            {
                "child": api.get(path).json(),
                "turn_id": admitted["turn_id"],
                "content": content,
            }
        ),
    )
    assert made.status_code == 201, made.text
    doc = made.json()
    original = api.get(documents.removesuffix("/documents") + "/contracts").json()["items"][0]
    reference = {
        "kind": "artifact",
        "object_id": doc["artifact_id"],
        "revision": "1",
        "sha256": doc["content_sha256"],
    }
    target, target_task = consumer_task(api, db, wid, task, original, reference)
    _, run = start_task(api, db, wid, target + "/native-run", target_task, prior_admissions=1)
    if withdraw:
        upstream = original["contract"]["source_refs"][0]["object_id"]
        assert api.delete(f"/api/workspaces/{wid}/artifacts/{upstream}").status_code == 204
    sends = []

    def provider(*args, **kwargs):
        sends.append(True)
        return output

    result = dispatch_reserved_chat_run(worker, settings, wid, run["run_id"], send=provider)
    assert (result.state, sends) == (("blocked", []) if withdraw else ("completed", [True]))
    with db() as session:
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
