"""A reviewed routine pins one version across owner edits and reviewer withdrawal."""
from datetime import datetime, timezone
import os
from uuid import uuid4

from fastapi.testclient import TestClient

from agentic_company.main import create_app
from test_chat_execution_path import configure_dispatch
from test_model_connections import master_key  # noqa: F401
from test_model_runs import setup
from test_security import grant, secured_client, signing_key  # noqa: F401


def test_reviewed_occurrence_keeps_exact_owner_version(tmp_path, monkeypatch, signing_key, master_key):
    database_url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL") or f"sqlite:///{tmp_path}/routine.db"
    if database_url.startswith("postgresql"):
        monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    with TestClient(create_app(database_url)) as local:
        wid, aid, _, provider, model = setup(local)
        configure_dispatch(local, wid, provider, model)
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(database_url, signing_key) as (client, _, token, _):
        grant(client, token, wid, "scheduler", "editor")
        grant(client, token, wid, "auditor", "reviewer")
        owner = {"Authorization": "Bearer " + token("scheduler")}
        reviewer = {"Authorization": "Bearer " + token("auditor")}
        clock = datetime.now(timezone.utc)
        path = f"/api/workspaces/{wid}/routines"
        definition = {"title": "Warehouse review", "objective": "Inspect the warehouse packing count",
                      "output_contract": "Record the selected warehouse discrepancy", "agent_id": aid,
                      "schedule": {"cadence": "daily", "zone": "UTC", "local_time": clock.strftime("%H:%M"),
                                   "start_on": clock.date().isoformat()},
                      "input_tokens": 10, "output_tokens": 5, "budget_unit": "USD", "per_occurrence_limit": 50,
                      "aggregate_limit": 150, "max_occurrences": 3, "confirm_workspace_visibility": True}
        create = {"request_id": str(uuid4()), "definition": definition}
        created = client.post(path, headers=owner, json=create)
        assert created.status_code == 201, created.text
        assert client.post(path, headers=owner, json=create).json() == created.json()
        changed = {**create, "definition": {**definition, "objective": "Check a different warehouse"}}
        assert client.post(path, headers=owner, json=changed).status_code == 409
        draft = created.json()
        route = f"{path}/{draft['routine_id']}"
        def binding(event):
            return {"expected_generation": event["generation"], "expected_version_sha256": event["version_sha256"]}
        review = {"request_id": str(uuid4()), **binding(draft), "decision": "accepted",
                  "note": "The captured scope and budget are acceptable."}
        assert client.post(route + "/review", headers=owner, json=review).status_code == 403
        approved = client.post(route + "/review", headers=reviewer, json=review)
        assert approved.status_code == 200, approved.text
        materialize = route + "/occurrences/materialize"
        occurrence = client.post(materialize, headers=owner, json=binding(approved.json()))
        assert occurrence.status_code == 201, occurrence.text
        assert client.post(materialize, headers=owner, json=binding(approved.json())).json() == occurrence.json()
        change = {"request_id": str(uuid4()), **binding(approved.json()),
                  "definition": {**definition, "per_occurrence_limit": 60, "aggregate_limit": 180}}
        successor = client.post(route + "/versions", headers=owner, json=change)
        assert successor.is_success, successor.text
        assert successor.json()["version_sha256"] != draft["version_sha256"]
        assert client.get(route + "/versions/1", headers=owner).json()["definition"]["per_occurrence_limit"] == 50
        assert client.get(route + "/versions/2", headers=reviewer).json()["definition"]["per_occurrence_limit"] == 60
        rows = client.get(route + "/occurrences", headers=owner).json()["items"]
        assert [(row["id"], row["routine_version"], row["version_sha256"]) for row in rows] == [
            (occurrence.json()["id"], 1, draft["version_sha256"])]
        assert client.post(materialize, headers=owner, json=binding(successor.json())).status_code == 409
        assert client.post(route + "/review", headers=reviewer,
                           json={**review, "request_id": str(uuid4())}).status_code == 409
        grant(client, token, wid, "auditor", "viewer")
        assert client.post(route + "/review", headers=reviewer, json={
            **review, **binding(successor.json()), "request_id": str(uuid4())}).status_code == 403
