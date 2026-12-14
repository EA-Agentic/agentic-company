"""Follow current assigned work and recover one failed Home data source."""
import json
import os
from pathlib import Path
from uuid import uuid4

import pytest
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_security import grant, secured, signing_key, workspace  # noqa: F401


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_returning_home_opens_exact_task_after_partial_read_failure(secured, theme, width):
    client, app, token, _ = secured
    wid = workspace(client, token, name="Packing desk")
    admin = {"Authorization": "Bearer " + token()}
    grant(client, token, wid, "reader", "viewer")
    title = "Reconcile shipment " + "A1234-" * 8 + "\u05d0\u05d1"
    saved = client.post(f"/api/workspaces/{wid}/manual-tasks", headers=admin, json={
        "title": title, "expected_result": "Count the units and confirm the exact packing list.",
        "request_id": str(uuid4()), "assign_to_self": True})
    assert saved.status_code == 201
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            options = {"viewport": {"width": width, "height": 768}, "color_scheme": theme}
            page = browser.new_page(extra_http_headers=admin, **options)
            home = f"{url}/workspaces/{wid}/overview"
            target = f"{url}/workspaces/{wid}/tasks/" + saved.json()["id"]
            page.goto(home)
            focus = page.get_by_role("region", name="Next action")
            link = focus.get_by_role("link", name="Open task")
            resources = page.get_by_role("region", name="Workspace resources")
            count = resources.get_by_role("link", name="Standalone tasks", exact=False)
            expect(focus.get_by_text(title, exact=True)).to_be_visible()
            expect(count).to_contain_text("1")
            def capture(state):
                if capture_dir := os.environ.get("RETURNING_HOME_CAPTURE"):
                    prefix = Path(capture_dir) / f"{state}-{width}-{theme}"
                    prefix.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
                    prefix.with_suffix(".json").write_text(json.dumps({
                        "route": f"/workspaces/{wid}/overview", "role": "admin", "theme": theme,
                        "viewport": page.viewport_size, "target": target.split(url)[1]}))
            capture("populated")
            link.focus()
            page.keyboard.press("Enter")
            expect(page).to_have_url(target)
            expect(page.get_by_role("heading", name=title)).to_be_visible()
            page.go_back()
            expect(page).to_have_url(home)
            expect(link).to_be_visible()
            def unavailable(route):
                route.fulfill(status=503, content_type="application/json", body='{"detail":"Unavailable"}')
            page.route("**/overview/resources", unavailable)
            page.get_by_role("button", name="Refresh overview").click()
            expect(resources.get_by_role("alert")).to_be_visible()
            expect(count).to_have_count(0)
            expect(link).to_have_attribute("href", target.split(url)[1])
            expect(focus.get_by_text(title, exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            capture("partial")
            page.unroute("**/overview/resources", unavailable)
            resources.get_by_role("button", name="Try again").click()
            expect(count).to_contain_text("1")
            viewer = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("reader")}, **options)
            viewer.goto(home)
            expect(viewer.get_by_role("region", name="Next action").get_by_role("link", name="Open Tasks")).to_be_visible()
            expect(viewer.get_by_text("No agent profiles are available in this workspace.")).to_be_visible()
            expect(viewer.get_by_role("region", name="Next action").get_by_role("link", name="Open reviews")).to_have_count(0)
