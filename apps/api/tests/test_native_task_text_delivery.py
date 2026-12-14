"""Verify continuation output through the Task, document, and independent review APIs."""
from hashlib import sha256
import json
from uuid import uuid4

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import ModelBudgetReservationRow, ModelRunCallRow, NativeDecisionRow
from agentic_company.mission_delivery_models import MissionDocumentOutputRow
from agentic_company.native_decisions import NativeDecisionError, parse_native_decision
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_native_decisions import envelope
from test_security import grant, secured_client, signing_key  # noqa: F401
from test_task_document_returns import attachment, review
from test_task_native_execution import native_task, start_task  # noqa: F401


def checked(reply, expected):
    assert reply.status_code == expected, reply.text
    return reply.json()


def continued_task(fixture):
    api, factory, _, wid, task_url, task, _, _ = fixture
    path = task_url + "/native-run"
    _, root = start_task(api, factory, wid, path, task)
    checked(api.post(path + "/pause", json={
        "expected_task_version": root["task_version"], "run_id": root["run_id"], "confirm": True,
    }), 200)
    request = {"expected_task_version": root["task_version"], "resume_from_run_id": root["run_id"],
               "output_tokens": 128}
    quote = checked(api.post(path + "/quote", json=request), 200)
    child = checked(api.post(path, json={
        **request, "request_id": str(uuid4()), "expected_quote_sha256": quote["quote_sha256"],
        "expected_resume_checkpoint_sha256": quote["resume_checkpoint_sha256"],
        "confirm_reservation_amount": quote["reservation_amount"], "budget_unit": quote["budget_unit"],
        "confirm_provider_send": True,
    }), 202)
    for field in ("turn_id", "task_version", "task_attempt", "conversation_id"):
        assert root[field] == child[field]
    return root, child


def dispatch_final(fixture, run, fields):
    _, _, worker, wid, _, _, _, model = fixture

    def send(*args, **kwargs):
        result = answer(model)
        result["choices"][0]["message"]["content"] = envelope({"kind": "final", "schema_version": 1, **fields})
        return result

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run["run_id"], send=send)
    assert outcome.state == "completed", outcome


def test_inline_task_child_delivery(native_task, signing_key, monkeypatch):
    api, factory, _, wid, task_url, task, documents, _ = native_task
    root, child = continued_task(native_task)
    content = "  ## Inventory\n\nCaf\u00e9: 7 crates.  \n"
    raw = content.encode()
    digest = sha256(raw).hexdigest()
    dispatch_final(native_task, child, {"text_deliverable": content})
    status = checked(api.get(task_url + "/native-run"), 200)
    assert status["response_sha256"] == digest
    with factory() as session:
        receipt = session.get(NativeDecisionRow, (wid, child["turn_id"]))
        origin = json.loads(receipt.decision_json)["origin"]
        assert (origin["run_id"], origin["task_id"], origin["task_version"]) == (
            child["run_id"], task["id"], root["task_version"])
        assert not session.query(MissionDocumentOutputRow).filter_by(workspace_id=wid).count()
        assert session.query(ModelRunCallRow).filter_by(run_id=root["run_id"]).count() == 0
        assert session.query(ModelRunCallRow).filter_by(run_id=child["run_id"]).count() == 1
        assert session.query(ModelBudgetReservationRow).filter_by(run_id=child["run_id"]).one().state == "settled"
    body = attachment({"child": checked(api.get(task_url), 200), "turn_id": root["turn_id"], "content": content})
    params = {"task_id": task["id"], "expected_task_version": child["task_version"], "sha256": digest}
    candidates = checked(api.get(documents + "/sources", params={"task_id": task["id"]}), 200)
    assert any(item["response_sha256"] == digest for item in candidates["items"])
    assert checked(api.get(f"{documents}/sources/{root['turn_id']}", params=params), 200)["content"] == content
    document = checked(api.post(documents, json=body), 201)
    assert checked(api.post(documents, json=body), 201)["id"] == document["id"]
    assert api.get(document["content_url"]).content == raw
    identity = document["source_refs"]["native_text_delivery"]
    assert identity["content_sha256"] == digest and identity["size_bytes"] == len(raw)
    for key, value in (("conversation_id", child["conversation_id"]), ("task_id", task["id"])):
        outputs = checked(api.get(f"/api/workspaces/{wid}/deliveries", params={key: value}), 200)
        assert any(item["output_ref"] == "document:" + document["id"] for item in outputs["items"])
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(factory.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (signed, _, token, _):
        grant(signed, token, wid, "delivery-reviewer", "reviewer")
        signed.headers["Authorization"] = "Bearer " + token("delivery-reviewer")
        assert checked(review(signed, documents, document), 201)["decision"] == "accepted"


def test_unavailable_task_final_denies_preview_and_direct_creation(native_task):
    api, factory, _, wid, task_url, task, documents, _ = native_task
    _, child = continued_task(native_task)
    summary = "Awaiting a referenced document."
    dispatch_final(native_task, child, {"summary": summary, "output_refs": [
        {"output_ref": "document:" + str(uuid4()), "content_sha256": "a" * 64}]})
    current = checked(api.get(task_url), 200)
    body = attachment({"child": current, "turn_id": child["turn_id"], "content": summary})
    params = {"task_id": task["id"], "expected_task_version": current["version"],
              "sha256": body["expected_response_sha256"]}
    assert checked(api.get(documents + "/sources", params={"task_id": task["id"]}), 200)["items"] == []
    assert api.get(f"{documents}/sources/{child['turn_id']}", params=params).status_code == 409
    assert api.post(documents, json=body).status_code == 409
    with factory() as session:
        assert not session.query(MissionDocumentOutputRow).filter_by(workspace_id=wid).count()


@pytest.mark.parametrize("fields", [
    {"text_deliverable": ""}, {"text_deliverable": "  "}, {"text_deliverable": "x" * 10001},
    {"text_deliverable": "\U0001f600" * 5000}, {"text_deliverable": "item", "output_refs": []},
    {"text_deliverable": "item", "summary": "summary"},
])
def test_inline_final_rejects_invalid_shape_or_size(fields):
    with pytest.raises(NativeDecisionError):
        parse_native_decision(envelope({"schema_version": 1, "kind": "final", **fields}), allow_task_text=True)


def test_unmarked_framing_keeps_the_reference_only_final_contract():
    with pytest.raises(NativeDecisionError):
        parse_native_decision(envelope({"schema_version": 1, "kind": "final", "text_deliverable": "item"}))


def test_unmarked_task_child_preserves_admitted_provider_framing(native_task, monkeypatch):
    from agentic_company import task_native_admission
    from agentic_company.native_decisions import NATIVE_DECISION_SYSTEM_PROMPT, TASK_TEXT_DELIVERY_MARKER

    api, _, worker, wid, task_url, _, _, model = native_task
    current_prompt = task_native_admission._task_prompt

    def legacy_prompt(*args, **kwargs):
        return current_prompt(*args, **kwargs).replace(" " + TASK_TEXT_DELIVERY_MARKER + "\n", " \n", 1)

    with monkeypatch.context() as legacy:
        legacy.setattr(task_native_admission, "_task_prompt", legacy_prompt)
        _, child = continued_task(native_task)
    observed = []

    def send(_url, _key, payload, **kwargs):
        observed.extend(item["content"] for item in payload["messages"] if item["role"] == "system")
        result = answer(model)
        result["choices"][0]["message"]["content"] = envelope({
            "schema_version": 1, "kind": "final", "text_deliverable": "Unadvertised protocol",
        })
        return result

    dispatch_reserved_chat_run(worker, SecuritySettings(), wid, child["run_id"], send=send)
    assert NATIVE_DECISION_SYSTEM_PROMPT in observed
    status = checked(api.get(task_url + "/native-run"), 200)
    assert status["blocker"] == "NATIVE_DECISION_INVALID"
    assert status["response_sha256"] is None


def test_document_projections_require_a_current_decision_receipt(native_task):
    api, factory, _, wid, task_url, task, documents, _ = native_task
    _, root = start_task(api, factory, wid, task_url + "/native-run", task)
    content = "Recorded inventory answer."
    dispatch_final(native_task, root, {"text_deliverable": content})
    body = attachment({"child": checked(api.get(task_url), 200), "turn_id": root["turn_id"], "content": content})
    document = checked(api.post(documents, json=body), 201)
    artifact = f"/api/workspaces/{wid}/artifacts/{document['artifact_id']}/content"
    assert api.get(artifact).content == content.encode()
    with factory.begin() as session:
        receipt = session.get(NativeDecisionRow, (wid, root["turn_id"]))
        receipt.decision_sha256 = "0" * 64
    replay = checked(api.post(documents, json=body), 201)
    assert replay["availability"] == "unavailable"
    assert replay["source_refs"] is None and replay["content_url"] is None
    assert api.get(document["content_url"]).status_code in (404, 409)
    assert api.get(artifact).status_code in (404, 409)
    assert review(api, documents, document).status_code in (403, 409)
    for endpoint in ("knowledge/sources/from-artifact", "knowledge/import-jobs"):
        imported = api.post(f"/api/workspaces/{wid}/{endpoint}", json={
            "request_id": str(uuid4()), "artifact_id": document["artifact_id"], "title": "Current source",
        })
        assert imported.status_code == 404, imported.text


def test_invalid_literal_unicode_is_a_typed_protocol_error():
    from agentic_company.native_decisions import NATIVE_DECISION_PREFIX

    content = NATIVE_DECISION_PREFIX + "\n" + json.dumps(
        {"schema_version": 1, "kind": "final", "text_deliverable": "\ud800"}, ensure_ascii=False,
    )
    with pytest.raises(NativeDecisionError):
        parse_native_decision(content, allow_task_text=True)
