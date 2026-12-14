"""Preserve private request context during the Team setup detour."""
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.main import create_app
from test_security import grant, secured, signing_key, workspace  # noqa: F401


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_home_to_team_and_back_keeps_unsent_request(tmp_path, width, theme):
    app = create_app(f"sqlite:///{tmp_path}/draft.db")
    with TestClient(app) as client:
        workspace = client.post("/api/workspaces", json={"name": "Packing", "blueprint_id": "blank"})
        assert workspace.status_code == 201
        wid = workspace.json()["id"]
        project = client.post(f"/api/workspaces/{wid}/projects", json={
            "name": "Packing list", "description": "Count packages", "request_id": str(uuid4())})
        assert project.status_code == 201
        pid = project.json()["id"]
        content = "Check the attached packing list. " + "\u05d0\u05d1" * 24
        with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": width, "height": 768}, color_scheme=theme)
                writes = []
                page.on("request", lambda r: writes.append(r.url) if r.method == "POST" else None)
                page.goto(f"{url}/workspaces/{wid}/overview")
                field = page.get_by_role("textbox", name="Ask the Assistant")
                field.fill(content)
                page.locator("summary").filter(has_text="Context & files").click()
                project_field = page.get_by_role("combobox", name="Project context")
                project_field.select_option(pid)
                field.evaluate("""el => {
                    const data = new DataTransfer();
                    data.items.add(new File(['sku,count'], 'packing.csv', {type:'text/csv'}));
                    el.dispatchEvent(new ClipboardEvent('paste', {bubbles:true, cancelable:true, clipboardData:data}));
                }""")
                attachments = page.get_by_role("list", name="Draft attachments")
                expect(attachments.get_by_text("packing.csv")).to_be_visible()
                entry = page.get_by_role("button", name="Continue in Assistant")
                entry.focus()
                page.keyboard.press("Enter")
                message = page.get_by_role("textbox", name="Message the Assistant")
                expect(message).to_have_value(content)
                expect(project_field).to_have_value(pid)
                expect(attachments.get_by_text("packing.csv")).to_be_visible()
                setup = page.locator(".assistant-composer").get_by_role("link", name="Team", exact=True)
                setup.focus()
                page.keyboard.press("Enter")
                expect(page).to_have_url(f"{url}/workspaces/{wid}/team")
                page.go_back()
                expect(message).to_have_value(content)
                expect(project_field).to_have_value(pid)
                expect(attachments.get_by_text("packing.csv")).to_be_visible()
                if capture_dir := os.environ.get("COMPOSER_DETOUR_CAPTURE"):
                    prefix = Path(capture_dir) / f"return-{width}-{theme}"
                    prefix.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
                    prefix.with_suffix(".json").write_text(json.dumps({
                        "route": f"/workspaces/{wid}/assistant", "role": "local_operator",
                        "theme": theme, "viewport": page.viewport_size,
                    }))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not writes


def test_partial_upload_and_lost_confirmation_reuse_private_request(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/retry.db")
    with TestClient(app) as client:
        workspace = client.post("/api/workspaces", json={"name": "Packing", "blueprint_id": "blank"})
        assert workspace.status_code == 201
        wid = workspace.json()["id"]
        base = f"/api/workspaces/{wid}"
        agent = client.post(base + "/organization/agents", json={"name": "Packing Assistant", "role": "Packing"})
        assert agent.is_success
        assert client.put(base + "/assistant/settings", json={
            "agent_id": agent.json()["id"], "expected_version": 0}).is_success
        with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": 390, "height": 844})
                uploads, messages, confirmations = [], [], []

                def upload(route):
                    params = parse_qs(urlsplit(route.request.url).query)
                    uploads.append((params["filename"][0], params["request_id"][0]))
                    if len(uploads) == 2:
                        route.abort("connectionreset")
                    else:
                        route.continue_()

                def confirm(route):
                    messages.append(route.request.post_data_json)
                    reply = route.fetch()
                    assert reply.ok, reply.text()
                    confirmations.append(reply.json())
                    if len(confirmations) == 1:
                        route.abort("connectionreset")
                    else:
                        route.fulfill(response=reply)

                page.route("**/artifacts?*", upload)
                page.route("**/assistant/requests", confirm)
                page.goto(f"{url}/workspaces/{wid}/assistant")
                page.get_by_role("textbox", name="Message the Assistant").fill("Compare the packing lists.")
                page.locator(".assistant-composer input[type=file]").set_input_files([
                    {"name": name, "mimeType": "text/plain", "buffer": name.encode()}
                    for name in ["first.txt", "second.txt"]])
                page.get_by_role("button", name="Save request").click()
                retry = page.get_by_role("button", name="Retry request")
                expect(retry).to_be_enabled()
                assert len(uploads) == 2 and not messages
                retry.click()
                expect(retry).to_be_enabled()
                assert uploads[:2] == uploads[2:] and len(confirmations) == 1
                retry.click()
                expect(page).to_have_url(f"{url}/workspaces/{wid}/assistant/" + confirmations[0]["conversation"]["id"])
                assert len(confirmations) == 2 and messages[0] == messages[1]
                assert len(uploads) == 4
                for field in ("conversation", "message", "turn"):
                    assert confirmations[0][field]["id"] == confirmations[1][field]["id"]
                assert len(messages[0]["attachments"]) == 2
                assert len({ref["artifact_id"] for ref in messages[0]["attachments"]}) == 2
                assert confirmations[1]["turn"]["run_id"] is None


def test_expired_editor_session_preserves_unsent_draft_only_for_same_identity(secured):
    client, app, token, _ = secured
    admin = {"Authorization": "Bearer " + token()}
    workspace = client.post("/api/workspaces", headers=admin, json={"name": "Packing", "blueprint_id": "blank"})
    assert workspace.status_code == 201
    wid = workspace.json()["id"]
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(extra_http_headers=admin, viewport={"width": 390, "height": 844})
            writes = []
            page.on("request", lambda r: writes.append(r.url) if r.method == "POST" else None)
            page.goto(f"{url}/workspaces/{wid}/assistant")
            message = page.get_by_role("textbox", name="Message the Assistant")
            message.fill("Private packing draft")
            page.locator(".assistant-composer input[type=file]").set_input_files({
                "name": "packing.txt", "mimeType": "text/plain", "buffer": b"item count"})
            page.set_extra_http_headers({"Authorization": "Bearer " + token(exp=1)})
            with page.expect_response(lambda r: r.url.endswith("/capabilities") and r.status == 401):
                page.get_by_role("button", name="Refresh access").click()
            dialog = page.get_by_role("dialog", name="Sign in again to continue")
            expect(dialog).to_be_visible()
            page.set_extra_http_headers({"Authorization": "Bearer " + token("other")})
            resume = dialog.get_by_role("button", name="I signed in — check session")
            resume.click()
            expect(dialog.get_by_text("The signed-in account changed.", exact=False)).to_be_visible()
            page.set_extra_http_headers(admin)
            resume.click()
            expect(dialog).not_to_be_visible()
            expect(message).to_have_value("Private packing draft")
            expect(page.get_by_role("list", name="Draft attachments").get_by_text("packing.txt")).to_be_visible()
            assert not writes


def test_late_saved_request_cannot_open_another_workspaces_thread(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/navigation.db")
    with TestClient(app) as client:
        workspaces = [client.post("/api/workspaces", json={"name": name, "blueprint_id": "blank"})
                      for name in ("Packing desk", "Receiving desk")]
        assert all(w.status_code == 201 for w in workspaces)
        first, second = [w.json()["id"] for w in workspaces]
        api_path = f"/api/workspaces/{first}"
        agent = client.post(api_path + "/organization/agents", json={"name": "Packing Assistant", "role": "Packing"})
        assert agent.is_success
        assert client.put(api_path + "/assistant/settings", json={
            "agent_id": agent.json()["id"], "expected_version": 0}).is_success
        with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": 1366, "height": 768})
                held = []

                def hold_reply(route):
                    reply = route.fetch()
                    assert reply.ok
                    held.append((route, reply))

                page.route("**/assistant/requests", hold_reply)
                page.goto(f"{url}/workspaces/{first}/assistant")
                page.get_by_role("textbox", name="Message the Assistant").fill("Private packing request")
                page.locator(".assistant-composer input[type=file]").set_input_files({
                    "name": "packing.txt", "mimeType": "text/plain", "buffer": b"private count"})
                page.get_by_role("button", name="Save request").click()
                expect(page.get_by_role("button", name="Preparing…")).to_be_disabled()
                page.get_by_role("button", name="Switch workspace, current:", exact=False).click()
                page.get_by_role("dialog", name="Switch workspace").get_by_role("link", name="Receiving desk").click()
                expect(page).to_have_url(f"{url}/workspaces/{second}/overview")
                assert len(held) == 1
                route, reply = held[0]
                with page.expect_response(lambda r: r.url.endswith("/assistant/requests")):
                    route.fulfill(response=reply)
                expect(page.get_by_role("textbox", name="Ask the Assistant")).to_have_value("")
                expect(page.get_by_role("list", name="Draft attachments", include_hidden=True)).to_have_count(0)
                expect(page).to_have_url(f"{url}/workspaces/{second}/overview")
                assert client.get(api_path + "/conversations").json()["items"][0]["id"] == reply.json()["conversation"]["id"]
                assert client.get(f"/api/workspaces/{second}/conversations").json()["items"] == []


def test_clipboard_image_and_home_handoff(tmp_path):
    from smoke_clipboard_attachments_browser import check

    app = create_app(f"sqlite:///{tmp_path}/clipboard.db")
    with TestClient(app) as client:
        workspace = client.post("/api/workspaces", json={"name": "Clipboard", "blueprint_id": "blank"})
        assert workspace.status_code == 201
        wid = workspace.json()["id"]
        project = client.post(f"/api/workspaces/{wid}/projects", json={
            "name": "Packing list", "description": "Count packages", "request_id": str(uuid4())})
        assert project.status_code == 201
        with serve(app, Path("apps/web/dist").resolve()) as url:
            check(url, wid, "/usr/bin/google-chrome")

def test_confirmed_downgrade_discards_draft_before_editor_access_returns(secured):
    client, app, token, _ = secured
    wid = workspace(client, token, name="Packing")
    grant(client, token, wid, "dispatcher", "editor")
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("dispatcher")})
            page.goto(f"{url}/workspaces/{wid}/assistant")
            field = page.get_by_role("textbox", name="Message the Assistant")
            field.fill("Private packing request")
            page.locator(".assistant-composer input[type=file]").set_input_files({
                "name": "packing.txt", "mimeType": "text/plain", "buffer": b"private count"})
            grant(client, token, wid, "dispatcher", "viewer")
            page.get_by_role("button", name="Refresh access").click()
            expect(page.get_by_text("viewer access", exact=True)).to_be_visible()
            expect(field).to_have_count(0)
            grant(client, token, wid, "dispatcher", "editor")
            page.get_by_role("button", name="Refresh access").click()
            expect(field).to_have_value("")
            expect(page.get_by_role("list", name="Draft attachments", include_hidden=True)).to_have_count(0)
