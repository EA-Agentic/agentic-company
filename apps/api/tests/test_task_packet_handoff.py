"""Fresh workers recover the exact leaf packet without unrelated private messages."""
import hashlib
import json
import multiprocessing
import os
from uuid import uuid4

import pytest

from agentic_company.agent_revision_codec import canonical_json
from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import ModelRunCallRow, make_session_factory
from agentic_company.native_decisions import TASK_TEXT_DELIVERY_MARKER
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_task_native_execution import native_task, start_task  # noqa: F401


def _replacement_worker(channel, url, expected_role, wid, run_id, model, original_prompt):
    engine, worker = make_session_factory(url, expected_role=expected_role)
    messages = []
    def send(_url, _key, payload, **_kwargs):
        messages.append(payload["messages"])
        return answer(model)
    try:
        outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run_id, send=send)
        user_messages = [msg["content"] for call in messages for msg in call if msg["role"] == "user"]
        channel.send((outcome.state, len(messages), user_messages == [original_prompt],
                      "A confidential message outside this Task." in json.dumps(messages)))
    finally:
        engine.dispose()
        channel.close()


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize("withdraw", [False, True])
def test_new_worker_recovers_exact_native_packet(native_task, withdraw):
    api, db, _, wid, url, task, _, model = native_task
    base = f"/api/workspaces/{wid}/conversations"
    unrelated = api.post(base, json={"request_id": str(uuid4()), "title": "Unrelated private work",
                                     "agent_id": task["owner_agent_id"]})
    assert unrelated.status_code == 201
    marker = "A confidential message outside this Task."
    msg = api.post(f"{base}/{unrelated.json()['id']}/messages", json={"request_id": str(uuid4()), "content": marker})
    assert msg.status_code == 201
    path = url + "/native-run"
    quote, root = start_task(api, db, wid, path, task)
    contract = api.get(url.rsplit("/tasks/", 1)[0] + "/contracts").json()["items"][0]
    refs = contract["contract"]["source_refs"]
    packet = json.loads(quote["prompt"].split(TASK_TEXT_DELIVERY_MARKER + "\n", 1)[1])
    assert packet["schema_version"] == 2 and packet["dependency_task_ids"] == []
    assert packet["restart_boundary"] == "same_attempt_verified_unsent"
    assert packet["source_inventory_sha256"] == hashlib.sha256(canonical_json(refs)).hexdigest()
    assert packet["contract_sha256"] == contract["contract_sha256"] and packet["requirements"]
    assert packet["output_contract"] == contract["contract"]["output_contract"]
    assert marker not in quote["prompt"] and refs[0]["object_id"] not in quote["prompt"]
    assert "Reviewed native input." not in quote["prompt"]
    pause = api.post(path + "/pause", json={"run_id": root["run_id"], "expected_task_version": root["task_version"],
                                            "confirm": True})
    assert pause.status_code == 200, pause.text
    req = {"expected_task_version": root["task_version"], "resume_from_run_id": root["run_id"], "output_tokens": 128}
    quoted = api.post(path + "/quote", json=req)
    assert quoted.status_code == 200, quoted.text
    q = quoted.json()
    confirmation = {**req, "request_id": str(uuid4()), "expected_quote_sha256": q["quote_sha256"],
        "budget_unit": q["budget_unit"], "confirm_reservation_amount": q["reservation_amount"], "confirm_provider_send": True}
    missing = api.post(path, json=confirmation)
    assert missing.status_code == 422 and missing.json()["detail"] == "Checkpoint continuation requires its own exact confirmation"
    assert api.post(path, json={**confirmation, "expected_resume_checkpoint_sha256": "0"*64}).status_code == 409
    child = api.post(path, json={**confirmation, "expected_resume_checkpoint_sha256": q["resume_checkpoint_sha256"]})
    assert child.status_code == 202, child.text
    if withdraw:
        assert api.delete(f"/api/workspaces/{wid}/artifacts/{refs[0]['object_id']}").status_code == 204
    model_url = os.getenv("AGENTIC_COMPANY_TEST_DB_MODEL_URL")
    url_for_worker = model_url or db.kw["bind"].url.render_as_string(hide_password=False)
    context = multiprocessing.get_context("spawn")
    reader, writer = context.Pipe(duplex=False)
    replacement = context.Process(target=_replacement_worker,
        args=(writer, url_for_worker, "agentic_company_model_worker" if model_url else None,
              wid, child.json()["run_id"], model, quote["prompt"]))
    try:
        replacement.start()
        writer.close()
        assert reader.poll(30), "Replacement worker did not report its dispatch"
        state, count, exact_prompt, leaked = reader.recv()
        replacement.join(10)
        assert replacement.exitcode == 0
    finally:
        reader.close()
        writer.close()
        if replacement.is_alive():
            replacement.terminate()
            replacement.join(10)
        replacement.close()
    assert count == int(not withdraw) and not leaked
    if withdraw:
        assert state == "blocked" and api.get(path).json()["response_sha256"] is None
    else:
        assert state == "completed" and exact_prompt
    with db() as session:
        assert session.query(ModelRunCallRow).filter_by(run_id=root["run_id"]).count() == 0
    assert api.get(path).json()["settlement_state"] == "settled"
