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
    pin["expected_coverage_sha256"] = first["coverage_sha256"]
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
    pin["expected_coverage_sha256"] = first["coverage_sha256"]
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


def test_mandatory_functional_check_requires_the_reviewed_contract_test_revision(tmp_path, signing_key, monkeypatch):
    import os
    from agentic_company.task_qa_registry import TaskQARecipeRow
    from test_functional_dependency_acceptance import signed_current_job
    from test_task_qa_bridge import setup_static_ready

    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    monkeypatch.setenv("AGENTIC_COMPANY_ENABLE_TASK_FUNCTIONAL_QA", "true")
    api_url = os.environ.get("AGENTIC_COMPANY_TEST_DB_API_URL")
    fixture_url = os.environ.get("AGENTIC_COMPANY_TEST_QA_OWNER_URL") if api_url else None
    database_url = api_url or f"sqlite:///{tmp_path / 'execution.db'}"
    with secured_client(database_url, signing_key, bootstrap=not api_url) as (signed, _, token, _):
        def participant(url, **kwargs):
            wid = url.split("/")[3]
            subject, role = ("developer", "editor") if url.endswith("/develop") else ("approver", "reviewer")
            grant(signed, token, wid, subject, role)
            return signed.post(url, headers={"Authorization": "Bearer " + token(subject)}, **kwargs)

        def bind_contract(_fixture, task):
            api = signed
            api.headers["Authorization"] = "Bearer " + token()
            mission_url = f"/api/workspaces/{task['workspace_id']}/missions/{task['mission_id']}"
            goal = checked(api.get(mission_url), 200)["objective"]
            checks = [{"id": key, "requirement_id": "REQ-QA", "description": "Check the reviewed output.",
                       "check_id": f"CHECK-{key}", "mandatory": key == "PINNED", "evidence_class": "functional_qa",
                       **({"test_revision_sha256": pin * 64} if pin else {})}
                      for key, pin in (("PINNED", "a"), ("OTHER", "f"), ("UNPINNED", None))]
            contracts = mission_url + "/contracts"
            draft = checked(api.post(contracts, json={"request_id": str(uuid4()), "expected_revision": 0,
                "source_plan_sha256": task["plan_sha256"], "change_summary": "Review the functional checker identity.",
                "contract": {"original_request": goal, "objective": goal, "requirements": [
                    {"id": "REQ-QA", "statement": "Verify the current artifact by running the approved tests."}],
                    "criteria": checks}}), 201)
            expected = {"expected_contract_sha256": draft["contract_sha256"]}
            coverage = [{"target_kind": "requirement", "target_id": "REQ-QA", "task_ids": [task["id"]],
                         "check_ids": [c["check_id"] for c in checks]}] + [
                {"target_kind": "criterion", "target_id": c["id"], "task_ids": [task["id"]],
                 "check_ids": [c["check_id"]]} for c in checks]
            saved = checked(api.post(contracts + "/1/coverage", json={**expected, "items": coverage}), 200)
            expected["expected_coverage_sha256"] = saved["coverage_sha256"]
            grant(signed, token, task["workspace_id"], "contract-reviewer", "reviewer")
            checked(api.post(contracts + "/1/approve", json=expected,
                headers={"Authorization": "Bearer " + token("contract-reviewer")}), 200)

        api, engine, db, _, mid, task, endpoint, delivery = setup_static_ready(
            tmp_path, participant_post=participant, before_start=bind_contract, database_url=fixture_url)
        try:
            job_id, version = signed_current_job(db, task, mid, delivery)
            reviewer = "independent-reviewer"
            grant(signed, token, task["workspace_id"], reviewer, "reviewer")
            checked(signed.post(endpoint + "/functional-qa/review", headers={"Authorization": "Bearer " + token(reviewer)},
                json={"job_id": job_id, "expected_version": version, "evidence_run_id": "sandbox-job-12345",
                      "verdict": "accepted", "note": "The signed receipt matches the current artifact.", "confirm": True}), 200)
            from agentic_company.task_qa_flow import TaskQAReceiptRow
            with db() as session:
                digest = session.get(TaskQAReceiptRow, "sandbox-job-12345").receipt_sha256
            ledger = endpoint.rsplit("/tasks/", 1)[0] + "/contracts/1"
            for key, status, verdict in (("OTHER", 409, None), ("UNPINNED", 201, "reported"), ("PINNED", 201, "pass")):
                result = signed.post(ledger + f"/criteria/{key}/evidence", json={"request_id": str(uuid4()),
                    "task_id": task["id"], "evidence_type": "functional_qa", "evidence_ref_id": job_id,
                    "check_identity": f"CHECK-{key}", "evidence_sha256": digest})
                assert result.status_code == status, result.text
                if verdict:
                    assert result.json()["verdict"] == verdict
            assert checked(signed.get(ledger + "/evidence"), 200)["verified_completion"]
            with db.begin() as session:
                session.get(TaskQARecipeRow, (task["id"], delivery["execution_id"])).test_revision_sha256 = "9" * 64
            assert not checked(signed.get(ledger + "/evidence"), 200)["verified_completion"]
        finally:
            api.__exit__(None, None, None)
            engine.dispose()
