"""Expired readiness on arrival can recover without a polling storm."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.main import create_app


@pytest.mark.parametrize("bad_expiry", ["2000-01-01T00:00:30Z", "unparseable"])
def test_expired_response_waits_for_explicit_refresh(tmp_path, bad_expiry):
    app = create_app(f"sqlite:///{tmp_path}/readiness.db")
    with TestClient(app) as client:
        created = client.post("/api/workspaces", json={"name": "Packing", "blueprint_id": "blank"})
        assert created.status_code == 201
        wid = created.json()["id"]
        with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": 390, "height": 844})
                requests = []
                recover = False

                def delayed(route):
                    response = route.fetch()
                    assert response.status == 200
                    payload = response.json()
                    requests.append(payload["action"])
                    if not recover:
                        payload.update(observed_at="2000-01-01T00:00:00Z", stale_after=bad_expiry)
                    route.fulfill(response=response, json=payload)

                page.route("**/action-readiness?*", delayed)
                page.goto(f"{url}/workspaces/{wid}/tasks/new")
                panel = page.get_by_role("region", name="Manual task readiness")
                expect(panel.get_by_text("This readiness snapshot expired.", exact=False)).to_be_visible(timeout=3000)
                assert requests == ["save_task"]
                recover = True
                panel.get_by_role("button", name="Refresh readiness").click()
                expect(panel.get_by_text("Ready to continue", exact=True)).to_be_visible()
                assert requests == ["save_task", "save_task"]
