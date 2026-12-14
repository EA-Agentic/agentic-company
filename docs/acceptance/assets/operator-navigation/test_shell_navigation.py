"""Navigate scoped workspace routes through the built shell and a disposable API."""
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.main import create_app


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_shell_preserves_scope_and_keyboard_navigation(tmp_path, width, theme):
    app = create_app(f"sqlite:///{tmp_path}/navigation.db")
    with TestClient(app) as client:
        response = client.post("/api/workspaces", json={"name": "Navigation fixture", "blueprint_id": "blank"})
        assert response.is_success, response.text
        workspace_id = response.json()["id"]
        other = client.post("/api/workspaces", json={"name": "Second workspace", "blueprint_id": "blank"})
        assert other.is_success, other.text
        title = "Verify shipment totals 123"
        task = client.post(f"/api/workspaces/{workspace_id}/manual-tasks", json={
            "request_id": str(uuid4()), "title": title, "expected_result": "Count reconciled"})
        assert task.status_code == 201, task.text
        task_id = task.json()["id"]
        with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                context = browser.new_context(viewport={"width": width, "height": 768}, color_scheme=theme)
                page = context.new_page()
                base = f"{url}/workspaces/{workspace_id}"
                page.goto(base + "/overview")
                mobile = width < 960
                trigger = page.get_by_role("button", name="Open workspace navigation")
                nav = (page.get_by_role("dialog", name="Workspace sections") if mobile
                       else page.get_by_role("navigation", name="Workspace areas"))
                if mobile:
                    trigger.focus()
                    page.keyboard.press("Enter")
                    expect(nav).to_be_visible()
                    page.keyboard.press("Escape")
                    expect(trigger).to_be_focused()
                    page.keyboard.press("Enter")
                else:
                    page.get_by_role("button", name="Compact workspace navigation").click()
                    page.reload()
                    page.get_by_role("button", name="Expand workspace navigation").click()
                for label in ("Home", "Assistant", "Work", "Inbox", "Team", "Knowledge", "Settings"):
                    expect(nav.get_by_role("link", name=label, exact=True)).to_be_visible()
                link = nav.get_by_role("link", name="Team", exact=True)
                expect(link).to_have_attribute("href", f"/workspaces/{workspace_id}/team")
                with context.expect_page() as opened:
                    link.click(modifiers=["Control"])
                sibling = opened.value
                expect(sibling).to_have_url(base + "/team")
                expect(sibling.get_by_role("heading", name="Team", exact=True).first).to_be_visible()
                sibling.close()
                expect(page).to_have_url(base + "/overview")
                link.focus()
                page.keyboard.press("Enter")
                expect(page).to_have_url(base + "/team")
                if mobile:
                    expect(nav).to_be_hidden()
                expect(page.locator("h1").first).to_be_focused()
                page.reload()
                expect(page.get_by_role("heading", name="Team", exact=True).first).to_be_visible()
                page.go_back()
                expect(page).to_have_url(base + "/overview")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                find = page.get_by_role("button", name="Find a page or action")
                if mobile:
                    trigger.click()
                    nav.get_by_role("button", name="Find a page or action").click()
                else:
                    find.click()
                query = page.get_by_role("combobox", name="Find a page or action")
                expect(query).to_be_focused()
                page.keyboard.press("Escape")
                expect(trigger if mobile else find).to_be_focused()
                page.keyboard.press("Control+k")
                query.fill("Tasks")
                expect(page.get_by_role("option", name="Tasks Work Page")).to_have_attribute("aria-selected", "true")
                query.press("Enter")
                expect(page).to_have_url(base + "/tasks")
                expect(trigger if mobile else find).to_be_focused()
                page.get_by_role("link", name=title).first.click()
                expect(page).to_have_url(base + "/tasks/" + task_id)
                expect(page.get_by_role("heading", name=title)).to_be_visible()
                page.reload()
                expect(page.get_by_role("heading", name=title)).to_be_visible()
                page.go_back()
                expect(page).to_have_url(base + "/tasks")
                foreign = f"/workspaces/{other.json()['id']}"
                with page.expect_response(lambda r: r.url.endswith(foreign + "/manual-tasks/" + task_id)) as denied:
                    page.goto(url + foreign + "/tasks/" + task_id)
                assert denied.value.status == 404
                expect(page.get_by_text(title, exact=True)).to_have_count(0)
                page.goto(base + "/team/agents/invalid")
                expect(page.get_by_role("heading", name="Page not found")).to_be_visible()
