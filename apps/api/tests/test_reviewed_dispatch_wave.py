"""Exercise the local advisory wave, durable replay and exact plan boundary."""
from hashlib import sha256
import os
from uuid import uuid4

from agentic_company.db import MissionRow, make_session_factory
from agentic_company.task_dispatcher import process_one
from test_mission_tasks import approve, close, new, setup
from test_task_dispatcher import create_agent
from test_workspace_invitations import parallel


def response(reply, code):
    assert reply.status_code == code, reply.text
    return reply.json()


def test_advisory_wave_rechecks_scope_and_dispatches_once(tmp_path, monkeypatch):
    api_url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    if api_url:
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    client, engine, factory, wid, mid, tasks, org = setup(tmp_path, database_url=api_url)
    worker_engine = None
    try:
        approve(client, tasks)
        create_agent(client, org, "Developer", ["coding"])
        create_agent(client, org, "Researcher", ["research"])
        leaves = [new(client, tasks, "first-leaf"), new(client, tasks, "second-leaf")]
        dependent = new(client, tasks, "synthesis", deps=[leaf["id"] for leaf in leaves])
        with factory() as session:
            mission = session.get(MissionRow, mid)
            original = mission.objective
            plan_sha = sha256(mission.proposal_json.encode()).hexdigest()
        contracts = f"/api/workspaces/{wid}/missions/{mid}/contracts"
        draft = response(client.post(contracts, json={
            "request_id": str(uuid4()), "expected_revision": 0, "source_plan_sha256": plan_sha,
            "change_summary": "Review the bounded wave work.",
            "contract": {"original_request": original, "objective": original,
                         "requirements": [{"id": "REQ-WAVE", "statement": "Review each independent report."}],
                         "criteria": [{"id": "CRIT-WAVE", "requirement_id": "REQ-WAVE", "check_id": "CHECK-WAVE",
                                       "description": "Verify the reviewed reports.", "evidence_class": "artifact"}]},
        }), 201)
        digest = draft["contract_sha256"]
        ids = [row["id"] for row in [*leaves, dependent]]
        coverage = [{"target_kind": kind, "target_id": target, "task_ids": ids, "check_ids": ["CHECK-WAVE"]}
                    for kind, target in (("requirement", "REQ-WAVE"), ("criterion", "CRIT-WAVE"))]
        response(client.post(contracts + "/1/coverage", json={"expected_contract_sha256": digest,
                                                              "items": coverage}), 200)
        response(client.post(contracts + "/1/approve", json={"expected_contract_sha256": digest}), 200)
        entries = [{"task_id": key, "expected_version": response(client.get(f"{tasks}/{key}"), 200)["version"],
                    "owner_capabilities": ["coding"], "specialist_capabilities": ["research"]} for key in ids]
        base = {"confirm": True, "expected_plan_sha256": plan_sha, "expected_contract_revision": 1,
                "expected_contract_sha256": digest}
        endpoint = tasks + "/dispatch-wave"
        for denied in ({**base, "tasks": entries[1:]}, {**base, "tasks": entries[:2], "expected_plan_sha256": "0"*64},
                       {**base, "tasks": [entries[0], {**entries[1], "specialist_capabilities": ["unavailable"]}]}):
            assert client.post(endpoint, json=denied).status_code == 409
        for key in ids:
            assert response(client.get(f"{tasks}/{key}/dispatch"), 200) is None
        payload = {**base, "tasks": entries[:2]}
        def submit():
            return client.post(endpoint, json=payload)

        results = parallel(submit, submit)
        assert any(reply.status_code == 202 for reply in results)
        assert all(reply.status_code in (202, 409) for reply in results)
        replay = response(submit(), 202)
        assert replay["replayed"] and {row["task_id"] for row in replay["dispatches"]} == set(ids[:2])
        worker = factory
        if api_url:
            worker_engine, worker = make_session_factory(os.environ["AGENTIC_COMPANY_TEST_DB_DISPATCHER_URL"],
                                                         expected_role="agentic_company_dispatcher")
        assert process_one(worker)
        assert process_one(worker)
        assert not process_one(worker)
        assert response(submit(), 202)["replayed"]
        for key in ids[:2]:
            detail = response(client.get(f"{tasks}/{key}"), 200)
            assert detail["state"] == "active" and detail["attempts"] == 1
        assert response(client.get(f"{tasks}/{ids[2]}"), 200)["readiness"] == "waiting_for_dependencies"
    finally:
        if worker_engine is not None:
            worker_engine.dispose()
        close(client, engine)
