"""Contract completion requires current mandatory evidence and independent review."""
from uuid import uuid4

import pytest

from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked, continued_task, dispatch_final
from test_security import grant, secured_client, signing_key  # noqa: F401
from test_task_document_returns import attachment, review
from test_task_native_execution import native_task  # noqa: F401


def test_optional_checks_cannot_implicitly_verify_mandatory_work(native_task):
    api, _, _, _, task_url, _, _, _ = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    first = checked(api.get(contracts), 200)["items"][0]
    contract = first["contract"]
    criterion, = contract["criteria"]
    added = checked(api.post(contracts, json={"request_id": str(uuid4()), "expected_revision": 1,
        "parent_revision": 1, "source_plan_sha256": first["source_plan_sha256"],
        "change_summary": "Make the acceptance check optional.",
        "contract": {**contract, "criteria": [{**criterion, "mandatory": False}]}}), 201)
    ledger = contracts + "/2/evidence"
    assert checked(api.get(ledger), 200)["verified_completion"] is False
    pin = {"expected_contract_sha256": added["contract_sha256"]}
    checked(api.post(contracts + "/2/coverage", json={**pin, "items": first["coverage"]}), 200)
    checked(api.post(contracts + "/2/approve", json=pin), 200)
    status = checked(api.get(ledger), 200)
    assert status["verified_completion"] is False
    assert status["criteria"][0]["requirement_id"] == contract["requirements"][0]["id"]


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize("independent", [False, True])
def test_reviewed_evidence_requires_a_current_independent_receipt(native_task, independent, signing_key, monkeypatch):
    api, db, _, wid, task_url, _, docs, _ = native_task
    _, execution = continued_task(native_task)
    content = "A deliverable with one independent check."
    dispatch_final(native_task, execution, {"text_deliverable": content})
    task = checked(api.get(task_url), 200)
    document = checked(api.post(docs, json=attachment({"child": task, "turn_id": execution["turn_id"], "content": content})), 201)
    if independent:
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        with secured_client(db.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (signed, _, token, _):
            grant(signed, token, wid, "criterion-reviewer", "reviewer")
            signed.headers["Authorization"] = "Bearer " + token("criterion-reviewer")
            checked(review(signed, docs, document), 201)
    else:
        checked(review(api, docs, document), 201)
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    add = contracts + "/1/criteria/CRIT-TASK/evidence"
    data = {"request_id": str(uuid4()), "task_id": task["id"], "evidence_type":"document_review",
            "evidence_ref_id":document["id"], "evidence_sha256":document["content_sha256"],
            "source_revision":str(document["revision"]),"check_identity":"CHECK-TASK"}
    # A user-supplied revision cannot override the recorded document generation.
    assert api.post(add, json={**data,"source_revision":"999"}).status_code == 409
    recorded = checked(api.post(add, json=data), 201)
    ledger = contracts + "/1/evidence"
    result = checked(api.get(ledger), 200)
    assert result["verified_completion"] is independent
    assert recorded["verdict"] == ("pass" if independent else "reported")
    assert result["criteria"][0]["requirement_id"] == "REQ-TASK"
    source = checked(api.get(contracts), 200)["items"][0]["contract"]["source_refs"][0]
    assert api.delete(f"/api/workspaces/{wid}/artifacts/{source['object_id']}").status_code == 204
    hidden = checked(api.get(ledger), 200)
    assert not hidden["verified_completion"] and hidden["criteria"][0]["status"] == "blocked"
    assert hidden["items"][0]["current_verdict"] == "unknown"
    assert document["id"] not in str(hidden) and document["content_sha256"] not in str(hidden)
    assert api.post(add, json=data).status_code in {404,409}


def test_workspace_view_does_not_disclose_another_actors_private_evidence(native_task, signing_key, monkeypatch):
    from test_managed_artifacts import upload

    api, db, _, wid, task_url, task, _, _ = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    private = checked(upload(api, wid, b"Private supporting source.", visibility="private"), 201)
    data = {"request_id": str(uuid4()), "task_id": task["id"], "evidence_type": "artifact",
            "evidence_ref_id": private["id"], "evidence_sha256": private["sha256"], "check_identity": "CHECK-TASK"}
    submit = contracts + "/1/criteria/CRIT-TASK/evidence"
    receipt = checked(api.post(submit, json=data), 201)
    assert receipt["verdict"] == "available"
    own = checked(api.get(contracts + "/1/evidence"), 200)
    assert own["items"][0]["evidence_ref_id"] == private["id"] and not own["verified_completion"]
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(db.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (signed, _, token, _):
        grant(signed, token, wid, "criterion-reader", "viewer")
        signed.headers["Authorization"] = "Bearer " + token("criterion-reader")
        projection = checked(signed.get(contracts + "/1/evidence"), 200)
        assert not projection["verified_completion"] and projection["items"] == [
            {"criterion_id": "CRIT-TASK", "current_verdict": "unknown"}]
        assert private["id"] not in str(projection) and private["sha256"] not in str(projection)
        assert signed.post(submit, json=data).status_code == 403


@pytest.mark.parametrize("native_task", ["native-wave"], indirect=True)
def test_completed_run_report_belongs_to_one_task(native_task):
    from hashlib import sha256
    from agentic_company.db import ModelRunRow

    api, db, _, _, task_url, task, _, _ = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    first = checked(api.get(contracts), 200)["items"][0]
    contract = first["contract"]
    criterion, = contract["criteria"]
    added = checked(api.post(contracts, json={"request_id": str(uuid4()), "expected_revision": 1,
        "parent_revision": 1, "source_plan_sha256": first["source_plan_sha256"],
        "change_summary": "Track the Model Run for its exact Task.",
        "contract": {**contract, "criteria": [{**criterion, "evidence_class": "model_run"}]}}), 201)
    pin = {"expected_contract_sha256": added["contract_sha256"]}
    checked(api.post(contracts + "/2/coverage", json={**pin, "items": first["coverage"]}), 200)
    checked(api.post(contracts + "/2/approve", json=pin), 200)
    fixture = (*native_task[:5], checked(api.get(task_url), 200), *native_task[6:])
    _, execution = continued_task(fixture)
    dispatch_final(fixture, execution, {"text_deliverable": "Evidence for exactly one Task."})
    with db() as session:
        run = session.get(ModelRunRow, execution["run_id"])
        digest = sha256(run.config_snapshot_json.encode()).hexdigest()
    data = {"request_id": str(uuid4()), "task_id": task["id"], "evidence_type": "model_run",
            "evidence_ref_id": execution["run_id"], "evidence_sha256": digest, "check_identity": "CHECK-TASK"}
    submit = contracts + "/2/criteria/CRIT-TASK/evidence"
    other = next(tid for tid in first["coverage"][0]["task_ids"] if tid != task["id"])
    rejected = api.post(submit, json={**data, "task_id": other})
    assert rejected.status_code == 409 and "output attempt" in rejected.json()["detail"], rejected.text
    recorded = checked(api.post(submit, json=data), 201)
    assert recorded["verdict"] == "reported"
    ledger = checked(api.get(contracts + "/2/evidence"), 200)
    assert not ledger["verified_completion"] and len(ledger["items"]) == 1
