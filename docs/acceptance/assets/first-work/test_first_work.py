"""Start real work in an empty workspace, then verify its read-only states."""
import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_security import grant, secured, signing_key  # noqa: F401


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_first_manual_task_and_read_only_work(secured, theme, width):
    client, app, token, _ = secured
    admin = {"Authorization": "Bearer " + token()}
    response = client.post("/api/workspaces", headers=admin, json={"name": "Packing desk", "blueprint_id": "blank"})
    assert response.status_code == 201
    wid = response.json()["id"]
    grant(client, token, wid, "reader", "viewer")
    title = "Reconcile shipment " + "A1234-" * 8 + "\u05d0\u05d1"
    outcome = "Count every unit on the packing list and report any discrepancy."
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            base = f"{url}/workspaces/{wid}"
            options = {"viewport": {"width": width, "height": 768}, "color_scheme": theme}
            reader = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("reader")}, **options)
            reader.goto(base + "/overview")
            expect(reader.get_by_text("Work will appear here when an editor creates it.", exact=True)).to_be_visible()
            expect(reader.get_by_role("link", name="Create a task", exact=True)).to_have_count(0)
            reader.goto(base + "/tasks/new")
            expect(reader.get_by_text("Creating a task requires editor access.")).to_be_visible()
            expect(reader.get_by_role("textbox", name="Task title")).to_have_count(0)
            page = browser.new_page(extra_http_headers=admin, **options)
            page.goto(url)
            page.get_by_role("link", name="Packing desk").click()
            entry = page.get_by_role("link", name="Create a task", exact=True)
            capture = os.environ.get("FIRST_WORK_CAPTURE_DIR")
            if capture:
                prefix = Path(capture) / f"home-{width}-{theme}"
                prefix.parent.mkdir(parents=True, exist_ok=True)
                entry.wait_for()
                page.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
            entry.focus()
            page.keyboard.press("Enter")
            expect(page).to_have_url(base + "/tasks/new")
            save = page.get_by_role("button", name="Create task", exact=True)
            save.focus()
            page.keyboard.press("Enter")
            expect(page.get_by_text("Check these fields")).to_be_visible()
            field = page.get_by_role("textbox", name="Task title", exact=False)
            expect(field).to_be_focused()
            field.fill(title)
            page.get_by_role("textbox", name="Expected result").fill(outcome)
            with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/manual-tasks")) as saved:
                save.click()
            assert saved.value.status == 201
            result = saved.value.json()
            if capture:
                prefix.with_suffix(".json").write_text(json.dumps({
                    "workspace_id": wid, "task_id": result["id"], "route": f"/workspaces/{wid}/overview",
                    "viewport": page.viewport_size, "role": "admin", "theme": theme}))
            expect(page).to_have_url(base + "/tasks/" + result["id"])
            expect(page.get_by_role("heading", name=title)).to_be_visible()
            expect(page.get_by_role("region", name="Standalone tasks").get_by_text(outcome, exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.evaluate(
                """Array.from(document.querySelectorAll('body *')).filter(e => e.getBoundingClientRect().right > innerWidth + 1)
                  .slice(0,20).map(e => [e.tagName,e.className,Math.round(e.getBoundingClientRect().right)])""")
            page.get_by_role("link", name="Back to work", exact=False).click()
            expect(page.get_by_role("link", name=title, exact=False).first).to_be_visible()
            archive = client.patch(f"/api/workspaces/{wid}/lifecycle", headers=admin,
                                   json={"expected_version": 1, "status": "archived"})
            assert archive.is_success
            page.goto(base + "/tasks")
            expect(page.get_by_role("link", name=title, exact=False).first).to_be_visible()
            expect(page.get_by_role("button", name="New task", exact=True)).to_have_count(0)
            page.goto(base + "/tasks/new")
            expect(page.get_by_text("Task creation is unavailable in this archived workspace.")).to_be_visible()
            expect(page.get_by_role("button", name="Create task", exact=True)).to_have_count(0)


def test_directory_reconciles_workspace_after_lost_create_response(secured):
    _, app, token, _ = secured
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token()})
            page.goto(url)
            page.get_by_role("button", name="Create your first workspace").click()
            page.get_by_label("Workspace name").fill("Dispatch desk")
            created_ids = []

            def lose_confirmation(route):
                if route.request.method != "POST":
                    route.continue_()
                    return
                response = route.fetch()
                assert response.status == 201
                created_ids.append(response.json()["id"])
                route.abort("connectionreset")

            page.route("**/api/workspaces", lose_confirmation)
            page.get_by_role("button", name="Create workspace").click()
            expect(page.get_by_role("button", name="Check workspaces before retrying")).to_be_disabled()
            page.get_by_role("link", name="Check your workspaces").click()
            recovered = page.get_by_role("link", name="Dispatch desk")
            expect(recovered).to_have_count(1)
            assert len(created_ids) == 1
            expect(recovered).to_have_attribute("href", f"/workspaces/{created_ids[0]}/overview")
