"""Measure available outputs and child decision provenance in a fresh native Task."""
import json
from uuid import uuid4

from agentic_company.db import NativeDecisionRow
from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_native_decisions import envelope
from test_task_native_execution import native_task, start_task  # noqa: F401


def run_final_with_unavailable_output(native_task):
    api, factory, worker, wid, task_url, task, _, model = native_task
    path = task_url + "/native-run"
    _, root = start_task(api, factory, wid, path, task)
    pause = {"expected_task_version": root["task_version"], "run_id": root["run_id"], "confirm": True}
    assert api.post(path + "/pause", json=pause).status_code == 200
    resume = {"expected_task_version": root["task_version"], "resume_from_run_id": root["run_id"],
              "output_tokens": 128}
    quoted = api.post(path + "/quote", json=resume)
    assert quoted.status_code == 200, quoted.text
    quote = quoted.json()
    admitted = api.post(path, json={
        **resume, "request_id": str(uuid4()), "expected_quote_sha256": quote["quote_sha256"],
        "expected_resume_checkpoint_sha256": quote["resume_checkpoint_sha256"],
        "confirm_reservation_amount": quote["reservation_amount"], "budget_unit": quote["budget_unit"],
        "confirm_provider_send": True,
    })
    assert admitted.status_code == 202, admitted.text
    child = admitted.json()
    assert child["conversation_id"] == root["conversation_id"]
    conversation = f"/api/workspaces/{wid}/conversations/{child['conversation_id']}"
    outputs = api.get(f"/api/workspaces/{wid}/deliveries", params={"conversation_id": child["conversation_id"]})
    assert outputs.status_code == 200, outputs.text
    assert outputs.json()["items"] == [] and outputs.json()["next_cursor"] is None
    assert api.post(conversation + "/messages", json={
        "request_id": str(uuid4()), "content": "Provide a reference for this Task."}).status_code == 409

    def send(*args, **kwargs):
        result = answer(model)
        result["choices"][0]["message"]["content"] = envelope({
            "schema_version": 1, "kind": "final", "summary": "Review the proposed document.",
            "output_refs": [{"output_ref": f"document:{uuid4()}", "content_sha256": "a" * 64}],
        })
        return result

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, child["run_id"], send=send)
    assert outcome.state == "completed", outcome
    with factory() as session:
        decision = session.get(NativeDecisionRow, (wid, child["turn_id"]))
        assert decision.kind == "final" and decision.run_id == child["run_id"]
        origin = json.loads(decision.decision_json)["origin"]
        assert origin["task_id"] == task["id"] and origin["task_version"] == child["task_version"]
        assert origin["turn_id"] == root["turn_id"] and origin["run_id"] != root["run_id"]
    status = api.get(path).json()
    assert status["blocker"] == "TASK_NATIVE_OUTPUT_UNAVAILABLE"
    assert status["response_sha256"] is None and not status["delivery_verified"]
    turns = api.get(conversation + "/turns")
    assert turns.status_code == 200, turns.text
    turn = next(item for item in turns.json()["items"] if item["id"] == child["turn_id"])
    assert turn["blocked_reason"] == "NATIVE_OUTPUT_UNAVAILABLE"
    assert turn["response_text"] is None and not turn["response_available"]

    return child


def test_fresh_task_child_final_with_no_available_output(native_task):
    run_final_with_unavailable_output(native_task)


def test_document_creation_respects_task_output_readiness(native_task):
    api, _, _, _, _, task, documents, _ = native_task
    child = run_final_with_unavailable_output(native_task)
    candidates = api.get(documents + "/sources", params={"task_id": task["id"]})
    assert candidates.status_code == 200
    offered = [item for item in candidates.json()["items"] if item["turn_id"] == child["turn_id"]]
    if offered:
        source, = offered
        created = api.post(documents, json={
            "request_id": str(uuid4()), "task_id": task["id"], "expected_task_version": source["task_version"],
            "confirm_task_delivery": True, "turn_id": source["turn_id"],
            "expected_response_sha256": source["response_sha256"], "title": "Synthetic decision summary",
            "filename": "summary.md", "visibility": "private",
        })
        assert created.status_code == 409, f"Unavailable Task output produced HTTP {created.status_code}"
    assert not offered, "Unavailable Task output was offered as a document source"
