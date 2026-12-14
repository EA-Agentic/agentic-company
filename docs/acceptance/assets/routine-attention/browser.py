"""Exercise the Goals routine-attention journey on a disposable Local API."""
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.main import create_app
from agentic_company.routine_models import RoutineOccurrenceRow
from test_chat_execution_path import configure_dispatch
from test_model_connections import master_key  # noqa: F401
from test_model_runs import setup


@pytest.mark.parametrize("width", [390, 1280])
def test_review_update_opens_exact_routine_and_acknowledges(tmp_path, master_key, width):
    app = create_app(f"sqlite:///{tmp_path}/routine.db")
    dist = Path("apps/web/dist").resolve()
    with TestClient(app) as client:
        wid, aid, _, provider, model = setup(client)
        configure_dispatch(client, wid, provider, model)
        definition = {"title": "Weekly ledger check", "objective": "Review the weekly ledger totals",
            "output_contract": "One paragraph on mismatched totals", "agent_id": aid,
            "schedule": {"cadence": "daily", "zone": "UTC", "local_time": "09:00", "start_on": "2026-01-01"},
            "input_tokens": 10, "output_tokens": 5, "budget_unit": "USD", "per_occurrence_limit": 50,
            "aggregate_limit": 3000, "max_occurrences": 60, "confirm_workspace_visibility": True}
        route = f"/api/workspaces/{wid}/routines"
        draft = client.post(route, json={"request_id": str(uuid4()), "definition": definition})
        assert draft.is_success, draft.text
        event = draft.json()
        reviewed = client.post(f"{route}/{event['routine_id']}/review", json={"request_id": str(uuid4()),
            "expected_generation": event["generation"], "expected_version_sha256": event["version_sha256"],
            "decision": "changes_required", "note": "Specify how to identify a missing ledger entry."})
        assert reviewed.is_success, reviewed.text
        with app.state.security.factory.begin() as session:
            for index in range(52):
                session.add(RoutineOccurrenceRow(workspace_id=wid, routine_id=event["routine_id"],
                    routine_version=1, routine_generation=1, version_sha256=event["version_sha256"],
                    source="synthetic-history", event_id=str(index), payload_sha256="b" * 64,
                    trigger_kind="event"))
        with serve(app, dist) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": width, "height": 844})
                page.goto(f"{url}/workspaces/{wid}/goals")
                page.get_by_role("button", name="My routine updates").click()
                updates = page.get_by_role("region", name="My routine updates")
                updates.get_by_text("Changes requested", exact=False).wait_for()
                updates.get_by_role("button", name="Mark as read").click()
                updates.get_by_role("button", name="Mark as read").wait_for(state="detached")
                updates.get_by_role("button", name="Weekly ledger check").click()
                page.get_by_role("heading", name="Weekly ledger check").wait_for()
                occurrences = page.get_by_text("event · blocked", exact=True)
                expect(occurrences).to_have_count(50)
                page.get_by_role("button", name="Load older occurrences").click()
                expect(occurrences).to_have_count(52)
                expect(page.get_by_role("button", name="Load older occurrences")).to_have_count(0)
                assert client.get(f"/api/workspaces/{wid}/routine-attention").json()["items"][0]["read"]
