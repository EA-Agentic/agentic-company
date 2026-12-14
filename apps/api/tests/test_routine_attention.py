"""Owner-scoped paging and acknowledgement through the routine attention API."""
from uuid import uuid4

from agentic_company.routine_models import RoutineEventRow, RoutineRow, RoutineVersionRow
from test_mission_tasks import agent, close, setup


def test_page_current_decisions_before_applying_limit_and_acknowledge_exact_cue(tmp_path):
    client, engine, factory, wid, _, _, org = setup(tmp_path)
    try:
        aid = agent(client, org, "Routine owner")
        ids = sorted(str(uuid4()) for _ in range(4))
        with factory.begin() as session:
            for index, (rid, kind) in enumerate(zip(ids, ("create", "pause", "archive", "changes_required"))):
                owner = "another-owner" if index == 2 else "local-operator"
                row = RoutineRow(id=rid, workspace_id=wid, owner=owner, generation=1,
                                 latest_version=1, state="draft")
                session.add(row)
                session.flush()
                session.add(RoutineVersionRow(workspace_id=wid, routine_id=rid, version=1,
                    agent_id=aid, content_json="{}", content_sha256="b" * 64, author=owner))
                session.flush()
                session.add(RoutineEventRow(workspace_id=wid, routine_id=rid, routine_version=1,
                    generation=1, version_sha256="b" * 64, kind=kind, authority="owner", actor=owner,
                    request_id=str(uuid4()), request_sha256="a" * 64))
        base = f"/api/workspaces/{wid}/routine-attention"
        first = client.get(base, params={"limit": 1}).json()
        assert first["next_after"] == ids[1] and first["truncated"]
        assert [item["kind"] for item in first["items"]] == ["pause"]
        last = client.get(base, params={"limit": 1, "after": first["next_after"]}).json()
        assert last["next_after"] is None and not last["truncated"]
        critical, = last["items"]
        assert critical["kind"] == "changes_required" and not critical["read"]
        ack = f"{base}/{ids[3]}/read"
        assert client.put(ack, json={"cue": "a" * 64}).status_code == 409
        for _ in range(2):
            assert client.put(ack, json={"cue": critical["cue"]}).json()["read"]
        assert client.put(f"{base}/{ids[2]}/read", json={"cue": critical["cue"]}).status_code == 404
        pref = f"/api/workspaces/{wid}/attention-preferences"
        assert client.put(pref, json={"expected_generation": 0, "show_optional": False}).status_code == 200
        optional, required = client.get(base).json()["items"]
        assert not optional["present"] and required["present"] and required["read"]
    finally:
        close(client, engine)
