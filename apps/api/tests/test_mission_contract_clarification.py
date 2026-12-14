"""Reviewers can return an exact draft, and only a revised draft can bind Tasks."""
from contextlib import ExitStack
from hashlib import sha256
import os
from uuid import uuid4

from agentic_company.db import MissionRow
from test_mission_tasks import approve, close, new, setup
from test_security import grant, secured_client, signing_key  # noqa: F401


def test_clarify_and_replace_a_conflicting_contract(tmp_path, monkeypatch, signing_key):
    database_url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    if database_url:
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    client, engine, factory, wid, mid, tasks, _ = setup(tmp_path, database_url=database_url)
    stack = ExitStack()
    try:
        approve(client, tasks)
        task = new(client, tasks, "prepare-archive")
        task_url = f"{tasks}/{task['id']}"
        contracts = tasks.removesuffix("/tasks") + "/contracts"
        with factory() as session:
            mission = session.get(MissionRow, mid)
            objective = mission.objective
            plan_hash = sha256(mission.proposal_json.encode()).hexdigest()
        contract = {
            "original_request": objective, "objective": objective,
            "requirements": [{"id": "STORE", "statement": "Retain the archive after delivery."}],
            "criteria": [{"id": "CHECK", "requirement_id": "STORE", "check_id": "VERIFY",
                          "description": "Check the reviewed retention interval.", "evidence_class": "artifact"}]}
        items = [{"target_kind": kind, "target_id": target, "check_ids": ["VERIFY"], "task_ids": [task["id"]]}
                 for kind, target in [("requirement", "STORE"), ("criterion", "CHECK")]]

        def draft(expected, parent, change):
            return author.post(contracts, headers=author_headers, json={"request_id": str(uuid4()), "expected_revision": expected,
                "parent_revision": parent, "source_plan_sha256": plan_hash, "contract": contract, "change_summary": change})

        def cover(number, response):
            assert response.status_code == 201, response.text
            pin = {"expected_contract_sha256": response.json()["contract_sha256"]}
            result = author.post(f"{contracts}/{number}/coverage", headers=author_headers, json={**pin, "items": items})
            assert result.status_code == 200, result.text
            return pin

        author, author_headers = client, {}
        pin = cover(1, draft(0, None, "Original retention policy."))
        assert client.post(contracts + "/1/approve", json=pin).status_code == 200
        original_task = client.get(task_url).json()
        contract["requirements"].append({"id": "ERASE", "statement": "Destroy the archive immediately on delivery."})
        contract["criteria"].append({"id": "DELETION", "requirement_id": "ERASE", "check_id": "REMOVED",
                                    "description": "Check the archive disposal record.", "evidence_class": "artifact"})
        items.extend({"target_kind": kind, "target_id": target, "check_ids": ["REMOVED"], "task_ids": [task["id"]]}
                     for kind, target in [("requirement", "ERASE"), ("criterion", "DELETION")])
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        author, _, token, _ = stack.enter_context(secured_client(
            database_url or engine.url.render_as_string(hide_password=False), signing_key))
        grant(author, token, wid, "contract-author", "admin")
        grant(author, token, wid, "contract-reviewer", "reviewer")
        grant(author, token, wid, "contract-reader", "viewer")
        author_headers = {"Authorization": "Bearer " + token("contract-author")}
        review_headers = {"Authorization": "Bearer " + token("contract-reviewer")}
        pin = cover(2, draft(1, 1, "Add disposal policy."))
        question = {**pin, "question": "When does retention end and disposal begin?", "requirement_ids": ["STORE", "ERASE"]}
        target = contracts + "/2/request-changes"
        def review(body):
            return author.post(target, headers=review_headers, json=body)

        for headers in [author_headers, {"Authorization": "Bearer " + token("contract-reader")}]:
            denied = author.post(target, headers=headers, json=question)
            assert denied.status_code == 403, denied.text
        for invalid, status in [({"expected_contract_sha256": "0"*64}, 409), ({"requirement_ids": ["MISSING"]}, 422),
                                ({"requirement_ids": ["STORE", "STORE"]}, 422)]:
            assert review({**question, **invalid}).status_code == status
            assert client.get(contracts).json()["items"][1]["state"] == "draft"
        returned = review(question)
        assert returned.status_code == 200, returned.text
        assert review(question).json() == returned.json()
        assert review({**question, "question": "Another finding."}).status_code == 409
        assert client.get(task_url).json() == original_task
        assert client.post(contracts + "/2/approve", json=pin).status_code == 404
        assert draft(2, 1, "No requirement changed.").status_code == 409
        contract["requirements"][1]["statement"] = "Destroy the archive when its retention interval ends."
        successor = draft(2, 1, "Dispose only after retention ends.")
        assert successor.status_code == 201, successor.text
        assert client.post(contracts + "/3/approve", json={"expected_contract_sha256": successor.json()["contract_sha256"]}).status_code == 409
        assert client.get(task_url).json() == original_task
        pin = cover(3, successor)
        stale = author.post(contracts + "/3/approve", headers=review_headers, json={**pin, "expected_coverage_sha256":"0"*64})
        assert stale.status_code == 409, stale.text
        assert client.get(task_url).json() == original_task
        mapping = client.get(contracts).json()["items"][2]["coverage_sha256"]
        result = author.post(contracts + "/3/approve", headers=review_headers, json={**pin, "expected_coverage_sha256":mapping})
        assert result.status_code == 200, result.text
        assert client.get(task_url).json()["contract_revision"] == 3
        history = client.get(contracts).json()["items"]
        assert [row["state"] for row in history] == ["superseded", "superseded", "approved"]
        assert history[1]["clarification"] == returned.json()
        assert history[1]["contract"]["requirements"][1]["statement"] == "Destroy the archive immediately on delivery."
    finally:
        stack.close()
        close(client, engine)
