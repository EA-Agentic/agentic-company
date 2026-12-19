"""Read-only recorded history, scoped cursors and evidence separation."""
from hashlib import sha256
from uuid import uuid4

from agentic_company.db import make_session_factory
from agentic_company.model_runs import prepare_model_run
from agentic_company.run_events import ModelRunStateEventRow
from test_model_connections import master_key  # noqa: F401
from test_workbench_jobs import completed_attempt  # noqa: F401


def test_read_only_history_rejects_foreign_cursor_and_redacts_missing_context(completed_attempt):
    client, wid, agent, rid, path, url = completed_attempt
    history = path + "/history"
    before = client.get(path).json()
    response = client.get(history)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store", response.text
    recorded = response.json()["attempts"][0]["recording"]
    assert recorded["output_sha256"] == sha256(b"Private result").hexdigest()
    assert "Private result" not in response.text and "Explain this briefly" not in response.text
    assert recorded["input_sha256"] is None and "inputs_unavailable" in recorded["reproduction_blockers"]
    assert not recorded["fork_available"] and not response.json()["reproduction_available"]
    events = f"{history}/{rid}/events"
    first = client.get(events, params={"limit": 1}).json()
    assert first["history_complete"] and first["items"][0]["state"] == "queued"
    rest = client.get(events, params={"after": first["next_cursor"]}).json()
    assert [row["state"] for row in rest["items"]] == ["dispatching", "completed"]
    assert client.get(events, params={"after": 2**80}).status_code == 409
    after = client.get(path).json()
    for snapshot in (before, after):
        del snapshot["native"]["observed_at"]
    assert before == after

    engine, factory = make_session_factory(url)
    try:
        with factory.begin() as session:
            other = prepare_model_run(session, wid, str(uuid4()), agent, 10).id
        with factory() as session:
            foreign = session.query(ModelRunStateEventRow).filter_by(run_id=other).one().id
        assert client.get(f"{history}/{other}/events").status_code == 404
        for route in [events, path + "/events"]:
            assert client.get(route, params={"after": foreign}).status_code == 409
    finally:
        engine.dispose()
