"""Exercise the Goals routine-attention journey on a disposable Local API."""
from contextlib import contextmanager
from pathlib import Path
import socket
import threading
import time
from uuid import uuid4

import pytest
import uvicorn
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from agentic_company.main import create_app
from test_chat_execution_path import configure_dispatch
from test_model_connections import master_key  # noqa: F401
from test_model_runs import setup


@contextmanager
def serve(app, dist):
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{spa_path:path}", include_in_schema=False)
    def index(spa_path: str):
        return FileResponse(dist / "index.html")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, lifespan="off", log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive()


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
            "aggregate_limit": 50, "max_occurrences": 1, "confirm_workspace_visibility": True}
        route = f"/api/workspaces/{wid}/routines"
        draft = client.post(route, json={"request_id": str(uuid4()), "definition": definition})
        assert draft.is_success, draft.text
        event = draft.json()
        reviewed = client.post(f"{route}/{event['routine_id']}/review", json={"request_id": str(uuid4()),
            "expected_generation": event["generation"], "expected_version_sha256": event["version_sha256"],
            "decision": "changes_required", "note": "Specify how to identify a missing ledger entry."})
        assert reviewed.is_success, reviewed.text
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
                assert client.get(f"/api/workspaces/{wid}/routine-attention").json()["items"][0]["read"]
