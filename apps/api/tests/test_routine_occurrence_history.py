"""Routine history must retain every admitted slot, including equal timestamps."""
from datetime import datetime, timezone
from uuid import uuid4

from agentic_company.routine_models import RoutineOccurrenceRow, RoutineRow, RoutineVersionRow
from test_mission_tasks import agent, close, setup


def test_history_pages_are_disjoint_and_bound_to_the_requested_routine(tmp_path):
    client, engine, factory, wid, _, _, org = setup(tmp_path)
    try:
        aid = agent(client, org, "History reader")
        primary, other = str(uuid4()), str(uuid4())
        ids = sorted(str(uuid4()) for _ in range(52))
        with factory.begin() as session:
            for rid in (primary, other):
                session.add(RoutineRow(id=rid, workspace_id=wid, owner="local-operator",
                                       generation=1, latest_version=1, state="reviewed"))
                session.flush()
                session.add(RoutineVersionRow(workspace_id=wid, routine_id=rid, version=1,
                            agent_id=aid, content_json="{}", content_sha256="b" * 64, author="local-operator"))
                session.flush()
            for item in ids:
                session.add(RoutineOccurrenceRow(id=item, workspace_id=wid, routine_id=primary,
                            routine_version=1, routine_generation=1, version_sha256="b" * 64,
                            source="history", event_id=item, payload_sha256="c" * 64, trigger_kind="event",
                            created_at=datetime(2026, 1, 1, tzinfo=timezone.utc)))
        base = f"/api/workspaces/{wid}/routines"
        page = client.get(f"{base}/{primary}/occurrences")
        assert page.status_code == 200 and page.json()["truncated"]
        assert [x["id"] for x in page.json()["items"]] == ids[:50]
        cursor = {"after": ids[49]}
        next_page = client.get(f"{base}/{primary}/occurrences", params=cursor)
        assert next_page.status_code == 200 and not next_page.json()["truncated"]
        assert [x["id"] for x in next_page.json()["items"]] == ids[50:]
        assert client.get(f"{base}/{primary}/occurrences", params=cursor).json() == next_page.json()
        assert client.get(f"{base}/{other}/occurrences", params=cursor).status_code == 422
    finally:
        close(client, engine)
