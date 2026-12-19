"""Fresh workers recover the exact leaf packet without unrelated private messages."""
import hashlib
import json
import multiprocessing
import os
from uuid import uuid4

import pytest

from agentic_company.agent_revision_codec import canonical_json
from agentic_company.db import ModelRunCallRow
from agentic_company.native_decisions import TASK_TEXT_DELIVERY_MARKER
from native_packet_worker_fixture import dispatch_replacement_worker
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_security import grant, secured_client, signing_key  # noqa: F401
from test_task_native_execution import native_task, start_task  # noqa: F401


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize("withdraw,amend", [(False, False), (True, False), (False, True)])
def test_new_worker_recovers_exact_native_packet(native_task, withdraw, amend):
    api, db, _, wid, url, task, _, model = native_task
    base = f"/api/workspaces/{wid}/conversations"
    unrelated = api.post(base, json={"request_id": str(uuid4()), "title": "Unrelated private work",
                                     "agent_id": task["owner_agent_id"]})
    assert unrelated.status_code == 201
    marker = "A confidential message outside this Task."
    msg = api.post(f"{base}/{unrelated.json()['id']}/messages", json={"request_id": str(uuid4()), "content": marker})
    assert msg.status_code == 201
    path = url + "/native-run"
    contracts = url.rsplit("/tasks/", 1)[0] + "/contracts"
    contract = api.get(contracts).json()["items"][0]
    if amend:
        updated = {**contract["contract"], "objective": "Report only the reviewed reservation amount.",
                   "decisions": [{"id": "LIMIT", "statement": "Omit unrelated estimates.",
                                  "check_id": "CHECK-LIMIT"}]}
        draft = api.post(contracts, json={"request_id": str(uuid4()), "expected_revision": 1,
            "parent_revision": 1, "source_plan_sha256": contract["source_plan_sha256"],
            "change_summary": "Narrow the report to reviewed costs.", "contract": updated})
        assert draft.status_code == 201, draft.text
        pin = {"expected_contract_sha256": draft.json()["contract_sha256"]}
        items = [*contract["coverage"], {"target_kind": "decision", "target_id": "LIMIT",
                                        "task_ids": [task["id"]], "check_ids": ["CHECK-LIMIT"]}]
        saved = api.post(contracts + "/2/coverage", json={**pin, "items": items})
        assert saved.status_code == 200, saved.text
        approved = api.post(contracts + "/2/approve", json={
            **pin, "expected_coverage_sha256": saved.json()["coverage_sha256"]})
        assert approved.status_code == 200, approved.text
        contract = api.get(contracts).json()["items"][1]
        task = api.get(url).json()
    quote, root = start_task(api, db, wid, path, task)
    refs = contract["contract"]["source_refs"]
    packet = json.loads(quote["prompt"].split(TASK_TEXT_DELIVERY_MARKER + "\n", 1)[1])
    assert packet["schema_version"] == 2 and packet["dependency_task_ids"] == []
    assert packet["contract_objective"] == contract["contract"]["objective"]
    assert packet["mission_objective"] == contract["contract"]["original_request"]
    assert packet["coverage_sha256"] == contract["coverage_sha256"]
    assert packet["decisions"] == contract["contract"]["decisions"]
    if amend:
        assert packet["contract_objective"] != packet["mission_objective"]
        assert packet["contract_revision"] == 2 and packet["decisions"][0]["id"] == "LIMIT"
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
    replacement = context.Process(target=dispatch_replacement_worker,
        args=(writer, url_for_worker, "agentic_company_model_worker" if model_url else None,
              wid, child.json()["run_id"], answer(model), quote["prompt"]))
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


def test_replacement_worker_cannot_send_after_editor_revocation(native_task, signing_key, monkeypatch):
    from agentic_company.chat_dispatch import dispatch_reserved_chat_run

    _, db, worker, wid, url, task, _, _ = native_task
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    path = url + "/native-run"
    with secured_client(db.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (api, app, token, _):
        grant(api, token, wid, "packet-editor", "editor")
        api.headers["Authorization"] = "Bearer " + token("packet-editor")
        _, root = start_task(api, db, wid, path, task)
        paused = api.post(path + "/pause", json={"run_id": root["run_id"],
            "expected_task_version": root["task_version"], "confirm": True})
        assert paused.status_code == 200, paused.text
        request = {"expected_task_version": root["task_version"], "resume_from_run_id": root["run_id"],
                   "output_tokens": 128}
        quote = api.post(path + "/quote", json=request)
        assert quote.status_code == 200, quote.text
        q = quote.json()
        confirmation = {**request, "request_id": str(uuid4()), "expected_quote_sha256": q["quote_sha256"],
            "expected_resume_checkpoint_sha256": q["resume_checkpoint_sha256"],
            "budget_unit": q["budget_unit"], "confirm_reservation_amount": q["reservation_amount"],
            "confirm_provider_send": True}
        child = api.post(path, json=confirmation)
        assert child.status_code == 202, child.text
        grant(api, token, wid, "packet-editor", "viewer")
        assert api.post(path, json=confirmation).status_code == 403
        result = dispatch_reserved_chat_run(worker, app.state.security.settings, wid, child.json()["run_id"],
            send=lambda *a, **k: pytest.fail("A revoked editor cannot dispatch a pinned packet"))
        assert result.state == "blocked"
        with db() as session:
            for run in (root, child.json()):
                assert session.query(ModelRunCallRow).filter_by(run_id=run["run_id"]).count() == 0


@pytest.mark.parametrize("native_task", ["typed_evidence"], indirect=True)
@pytest.mark.parametrize("withdraw_review", [False, True])
def test_reviewed_dependency_packet_rechecks_producer(native_task, withdraw_review):
    from agentic_company.chat_dispatch import dispatch_reserved_chat_run
    from agentic_company.oidc import SecuritySettings
    from test_task_document_returns import attachment, review

    api, db, worker, wid, url, task, documents, model = native_task
    _, source = start_task(api, db, wid, url + "/native-run", task)
    response = answer(model)
    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, source["run_id"],
                                         send=lambda *a, **k: response)
    assert outcome.state == "completed"
    content = response["choices"][0]["message"]["content"]
    output = api.post(documents, json=attachment({"child": api.get(url).json(),
        "turn_id": source["turn_id"], "content": content}))
    assert output.status_code == 201, output.text
    document = output.json()
    accepted = review(api, documents, document)
    assert accepted.status_code == 201, accepted.text
    tasks = url.rsplit("/", 1)[0]
    consumer = next(t for t in api.get(tasks).json() if t["task_key"] == "reviewed-document")
    target = f"{tasks}/{consumer['id']}"
    assigned = api.post(target + "/assign", json={"expected_version": consumer["version"],
                                                  "agent_id": task["owner_agent_id"]})
    assert assigned.status_code == 200, assigned.text
    quote, run = start_task(api, db, wid, target + "/native-run", assigned.json(), prior_admissions=1)
    packet = json.loads(quote["prompt"].split(TASK_TEXT_DELIVERY_MARKER + "\n", 1)[1])
    assert packet["restart_boundary"] == "review_current_sources"
    assert packet["dependency_task_ids"] == [task["id"]]
    selected, = packet["reviewed_document_inputs"]
    assert selected["output_id"] == document["id"] and selected["sha256"] == document["content_sha256"]
    assert selected["revision"] == document["revision"]
    if withdraw_review:
        document["review_version"] = accepted.json()["review_version"]
        rejected = review(api, documents, document, decision="rejected")
        assert rejected.status_code == 201, rejected.text
    payloads = []

    def send(_url, _key, payload, **kwargs):
        payloads.append(payload["messages"])
        return answer(model)

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run["run_id"], send=send)
    if withdraw_review:
        assert outcome.state == "blocked" and not payloads
    else:
        assert outcome.state == "completed" and len(payloads) == 1
        sources, = [msg["content"] for msg in payloads[0] if msg["content"].startswith("Reviewed source documents")]
        material, = json.loads(sources.split("\n", 1)[1])
        assert material["text"] == content and material["task_id"] == task["id"]
        assert material["sha256"] == document["content_sha256"]
