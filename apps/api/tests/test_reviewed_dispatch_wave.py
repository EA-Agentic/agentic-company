"""Exercise the local advisory wave, durable replay and exact plan boundary."""
from contextlib import ExitStack
from hashlib import sha256
import os
from uuid import uuid4

import pytest

from agentic_company.collaboration_worker import process_one as advise
from agentic_company.db import MissionRow, make_session_factory
from agentic_company.mission_graph import PlanDraft, PlanTask
from agentic_company.mission_task_worker import process_one as reconcile
from agentic_company.task_dispatcher import process_one
from test_mission_tasks import approve, close, new, setup
from test_task_dispatcher import create_agent
from test_workspace_invitations import parallel


def response(reply, code):
    assert reply.status_code == code, reply.text
    return reply.json()


@pytest.mark.parametrize("deferred", [True, False])
def test_advisory_wave_rechecks_scope_and_dispatches_once(tmp_path, monkeypatch, deferred):
    api_url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    if api_url:
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    client, engine, factory, wid, mid, tasks, org = setup(tmp_path, database_url=api_url)
    worker_engine = None
    try:
        if deferred:
            plan = PlanDraft(summary="Prepare and synthesize independent advisory results.",
                steps=["Review both leaves before synthesis"], acceptance_criteria=["Review both leaf outputs."],
                tasks=[PlanTask(key=key, title="Prepare " + key, deliverable="Produce approved advice.",
                                required_capabilities=["coding"], depends_on=deps)
                       for key, deps in [("first-leaf", []), ("second-leaf", []),
                                         ("synthesis", ["first-leaf", "second-leaf"])]])
            with factory.begin() as session:
                session.get(MissionRow, mid).proposal_json = plan.model_dump_json()
        approve(client, tasks)
        create_agent(client, org, "Developer", ["coding"])
        create_agent(client, org, "Researcher", ["research"])
        if deferred:
            graph = {row["task_key"]: row for row in response(client.post(
                tasks + "/from-plan", json={"confirm": True}), 201)}
            leaves, dependent = [graph["first-leaf"], graph["second-leaf"]], graph["synthesis"]
        else:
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
        if deferred:
            endpoint = tasks + "/dispatch-plan"
        payload = {**base, "tasks": entries if deferred else entries[:2]}
        def submit():
            return client.post(endpoint, json=payload)

        results = parallel(submit, submit)
        assert any(reply.status_code == 202 for reply in results)
        assert all(reply.status_code in (202, 409) for reply in results)
        replay = response(submit(), 202)
        assert replay["replayed"] and {row["task_id"] for row in replay["dispatches"]} == set(ids if deferred else ids[:2])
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
        if deferred:
            with ExitStack() as stack:
                def role(name, expected):
                    if not api_url:
                        return factory, "sqlite:///unused"
                    url = os.environ[f"AGENTIC_COMPANY_TEST_DB_{name}_URL"]
                    db, scoped = make_session_factory(url, expected_role=expected)
                    stack.callback(db.dispose)
                    return scoped, url

                adviser, url = role("ADVISORY", "agentic_company_advisory_worker")
                coordinator, _ = role("TASK_COORDINATOR", "agentic_company_task_coordinator")
                for _ in leaves:
                    assert advise(adviser, url, adviser=lambda *_: {
                        "answer": "The bounded advisory scenario requires a separate integration check.",
                        "uncertainty": "The evidence does not establish a functional QA result."})
                    assert reconcile(coordinator)
                for key in ids[:2]:
                    assert not process_one(worker)
                    path = f"{tasks}/{key}"
                    leaf = response(client.get(path), 200)
                    assert leaf["state"] == "review_ready"
                    response(client.post(path + "/review", json={"expected_version": leaf["version"],
                             "decision": "accepted", "note": "Accepted the exact bounded advice."}), 200)
                # Re-enter the durable queue without a second scheduling request.
                assert process_one(worker)
                assert not process_one(worker)
                successor = response(client.get(f"{tasks}/{ids[2]}"), 200)
                assert successor["state"] == "active" and successor["attempts"] == 1
                assert response(submit(), 202)["replayed"]
    finally:
        if worker_engine is not None:
            worker_engine.dispose()
        close(client, engine)
