"""Verify the shell and command palette against live OIDC workspace roles."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_security import grant, secured, signing_key, workspace  # noqa: F401


@pytest.mark.parametrize("width", [320, 390, 1366])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_scoped_navigation_and_archive(secured, width, theme):
    client, app, token, _ = secured
    wid = workspace(client, token, name="Navigation workshop")
    other = workspace(client, token, name="Separate workspace")
    grant(client, token, wid, "reader", "viewer")
    title = "Shipment " + ("batch-" * 12) + "\u05d0\u05d1 123"
    created = client.post(f"/api/workspaces/{wid}/manual-tasks", headers={"Authorization": "Bearer " + token()},
                          json={"request_id": str(uuid4()), "title": title,
                                "expected_result": "Inspect the incoming shipment and record the verified count."})
    assert created.status_code == 201, created.text
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(viewport={"width": width, "height": 768}, color_scheme=theme,
                                    extra_http_headers={"Authorization": "Bearer " + token("reader")})
            page.goto(url)
            expect(page.get_by_text("Separate workspace", exact=True)).to_have_count(0)
            page.get_by_role("link", name="Navigation workshop", exact=False).click()
            base = f"{url}/workspaces/{wid}"
            expect(page).to_have_url(base + "/overview")
            mobile = width < 960
            trigger = page.get_by_role("button", name="Open workspace navigation")
            for label, route in (("Team", "team"), ("Knowledge", "knowledge"), ("Inbox", "reviews"),
                                 ("Settings", "settings"), ("Assistant", "assistant"),
                                 ("Home", "overview"), ("Work", "tasks")):
                if mobile:
                    trigger.click()
                    nav = page.get_by_role("dialog", name="Workspace sections")
                else:
                    nav = page.get_by_role("navigation", name="Workspace areas")
                nav.get_by_role("link", name=label, exact=True).click()
                expect(page).to_have_url(f"{base}/{route}")
            page.get_by_role("link", name=title).first.click()
            expect(page).to_have_url(base + "/tasks/" + created.json()["id"])
            expect(page.get_by_role("heading", name=title)).to_be_visible()
            masthead = page.locator(".app-masthead")
            expect(masthead.locator(".workspace-switcher-button")).to_have_count(0)
            crumb = masthead.get_by_role("link", name="Navigation workshop", exact=True)
            expect(crumb).to_be_visible()
            assert crumb.evaluate("el => el.scrollWidth <= el.clientWidth")
            account = masthead.locator(".account-menu summary").first
            assert account.bounding_box()["x"] + account.bounding_box()["width"] <= width
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            output = os.getenv("NAVIGATION_CAPTURE_DIR")
            if output:
                Path(output).mkdir(parents=True, exist_ok=True)
                prefix = Path(output) / f"task-reader-{width}-{theme}"
                page.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
                prefix.with_suffix(".json").write_text(json.dumps({
                    "entry_route": "/", "route": urlsplit(page.url).path,
                    "viewport": page.viewport_size, "theme": theme, "role": "viewer"}))
            page.go_back()
            expect(page).to_have_url(base + "/tasks")
            page.keyboard.press("Control+k")
            dialog = page.get_by_role("dialog", name="Find a page or action")
            search = dialog.get_by_role("combobox")
            for unavailable in ("Create a task", "Settings"):
                search.fill(unavailable)
                expect(dialog.get_by_role("option")).to_have_count(0)
            page.keyboard.press("Escape")
            page.goto(f"{url}/workspaces/{other}/tasks")
            expect(page.get_by_role("heading", name=title)).to_have_count(0)
            archive = client.patch(f"/api/workspaces/{wid}/lifecycle", headers={"Authorization": "Bearer " + token()},
                                   json={"expected_version": 1, "status": "archived"})
            assert archive.is_success, archive.text
            admin = browser.new_page(viewport={"width": width, "height": 768}, color_scheme=theme,
                                     extra_http_headers={"Authorization": "Bearer " + token()})
            admin.goto(base + "/tasks")
            expect(admin.get_by_role("heading", name="Tasks", exact=True).first).to_be_visible()
            admin.keyboard.press("Control+k")
            commands = admin.get_by_role("dialog", name="Find a page or action")
            commands.get_by_role("combobox").fill("Create a task")
            expect(commands.get_by_role("option")).to_have_count(0)
            commands.get_by_role("combobox").fill("Settings")
            expect(commands.get_by_role("option")).to_have_count(1)
