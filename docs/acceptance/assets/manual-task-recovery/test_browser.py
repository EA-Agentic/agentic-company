"""Exercise the Task create route with real API sessions, permissions and write receipts."""

import os
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.main import create_app
from agentic_company.security import SESSION_COOKIE
from smoke_ux1_session_browser import run as legacy_session_selector
from test_security import grant, signing_key  # noqa: F401
from test_workspace_invitations import browser_member, oidc_workspace  # noqa: F401


DIST = Path("apps/web/dist").resolve()
CHROME = os.environ.get("CHROME_EXECUTABLE")


def test_original_session_selector(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/legacy.db")
    with TestClient(app) as client:
        response = client.post(
            "/api/workspaces", json={"name": "Task draft fixture", "blueprint_id": "blank"}
        )
        assert response.status_code == 201
        with serve(app, DIST) as origin:
            legacy_session_selector(origin, response.json()["id"], CHROME)


def install_cookie(browser_context, member):
    browser_context.clear_cookies()
    browser_context.add_cookies(
        [
            {
                "name": SESSION_COOKIE,
                "value": member.cookies.get(SESSION_COOKIE),
                "domain": "127.0.0.1",
                "path": "/",
                "secure": True,
                "httpOnly": True,
                "sameSite": "Lax",
            }
        ]
    )


def test_real_session_recovery_retains_uncertain_request(oidc_workspace):
    ctx = oidc_workspace
    actor = "editor-" + uuid4().hex
    grant(ctx.admin, ctx.token, ctx.wid, actor, "editor")
    title = "Reconcile a received shipment"
    outcome = "Quantities match the received units"
    with serve(ctx.app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
        executable_path=CHROME
    ) as browser:
        browser_context = browser.new_context(viewport={"width": 390, "height": 844})
        page = browser_context.new_page()
        sent = []

        def intercept_create(route):
            if route.request.method != "POST":
                route.continue_()
                return
            sent.append(route.request.post_data_json)
            # Present the registered OIDC origin while the fixture serves the production build on loopback.
            response = route.fetch(
                headers={**route.request.all_headers(), "Origin": ctx.app.state.security.settings.public_url}
            )
            assert response.status in {200, 201}, response.text()
            if len(sent) == 1:
                route.abort()
            else:
                route.fulfill(response=response)

        page.route("**/manual-tasks", intercept_create)
        with browser_member(ctx, actor) as first:
            install_cookie(browser_context, first)
            page.goto(f"{origin}/workspaces/{ctx.wid}/tasks/new")
            field = page.get_by_role("textbox", name="Task title", exact=True)
            field.fill(title)
            page.get_by_role("textbox", name="Expected result", exact=True).fill(outcome)
            page.get_by_role("button", name="Create task", exact=True).click()
            expect(page.get_by_role("button", name="Retry same request")).to_be_visible()
            assert len(sent) == 1
            assert first.post("/api/auth/logout").is_success
            page.get_by_role("button", name="Refresh access", exact=True).click()
            modal = page.get_by_role("dialog", name="Sign in again to continue")
            expect(modal).to_be_visible()
            expect(field).to_have_count(0)
            with browser_member(ctx, "unrelated-" + uuid4().hex) as stranger:
                install_cookie(browser_context, stranger)
                modal.get_by_role("button", name="I signed in — check session").click()
                expect(modal.get_by_text("The signed-in account changed.", exact=False)).to_be_visible()
                expect(field).to_have_count(0)
            with browser_member(ctx, actor) as renewed:
                install_cookie(browser_context, renewed)
                modal.get_by_role("button", name="I signed in — check session").click()
                expect(modal).to_be_hidden()
                expect(field).to_have_value(title)
                expect(field).to_be_disabled()
                expect(page.get_by_role("textbox", name="Expected result", exact=True)).to_have_value(outcome)
                assert len(sent) == 1
                page.get_by_role("button", name="Retry same request").click()
                expect(page.get_by_role("heading", name=title, exact=True)).to_be_visible()
                assert len(sent) == 2 and sent[0] == sent[1]
                all_tasks = renewed.get(ctx.url + "/manual-tasks").json()["items"]
                assert sum(task["title"] == title for task in all_tasks) == 1
        browser_context.close()


@pytest.mark.parametrize("change", ["revoked", "downgraded", "different_identity"])
def test_confirmed_scope_change_discards_private_form(oidc_workspace, change):
    ctx = oidc_workspace
    actor = "first-" + uuid4().hex
    member_id = grant(ctx.admin, ctx.token, ctx.wid, actor, "editor")
    other = "second-" + uuid4().hex
    grant(ctx.admin, ctx.token, ctx.wid, other, "editor")
    with serve(ctx.app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
        executable_path=CHROME
    ) as browser:
        browser_context = browser.new_context(viewport={"width": 1280, "height": 844})
        page = browser_context.new_page()
        with browser_member(ctx, actor) as first:
            install_cookie(browser_context, first)
            page.goto(f"{origin}/workspaces/{ctx.wid}/tasks/new")
            field = page.get_by_role("textbox", name="Task title", exact=True)
            field.fill("Private draft for the first editor")
            if change == "different_identity":
                with browser_member(ctx, other) as second:
                    install_cookie(browser_context, second)
                    page.reload()
                    expect(field).to_have_value("")
            else:
                if change == "revoked":
                    result = ctx.admin.delete(ctx.url + "/members/" + member_id, headers=ctx.bearer)
                    assert result.status_code == 204, result.text
                else:
                    grant(ctx.admin, ctx.token, ctx.wid, actor, "viewer")
                page.get_by_role("button", name="Refresh access", exact=True).click()
                expect(
                    page.get_by_text("Creating a task requires editor access.", exact=True)
                ).to_be_visible()
                expect(field).to_have_count(0)
                grant(ctx.admin, ctx.token, ctx.wid, actor, "editor")
                label = "Retry access" if change == "revoked" else "Refresh access"
                page.get_by_role("button", name=label, exact=True).click()
                expect(field).to_have_value("")
        browser_context.close()


def test_access_refresh_while_save_is_in_flight(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/inflight.db")
    with TestClient(app) as client:
        created = client.post("/api/workspaces", json={"name": "In-flight fixture", "blueprint_id": "blank"})
        assert created.status_code == 201
        wid = created.json()["id"]
        with serve(app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
            executable_path=CHROME
        ) as browser:
            page = browser.new_page()
            held = []
            requests = []

            def hold_first_response(route):
                if route.request.method != "POST":
                    route.continue_()
                    return
                requests.append(route.request.post_data_json)
                response = route.fetch()
                assert response.status in {200, 201}
                if len(requests) == 1:
                    held.append((route, response))
                else:
                    route.fulfill(response=response)

            page.route("**/manual-tasks", hold_first_response)
            page.goto(f"{origin}/workspaces/{wid}/tasks/new")
            field = page.get_by_role("textbox", name="Task title", exact=True)
            field.fill("Save once during refresh")
            page.get_by_role("textbox", name="Expected result", exact=True).fill("Exactly one durable task")
            page.get_by_role("button", name="Create task", exact=True).click()
            expect(page.get_by_role("button", name="Saving…")).to_be_visible()
            page.get_by_text("Local operator access", exact=True).click()
            page.get_by_role("button", name="Refresh access", exact=True).click()
            retry = page.get_by_role("button", name="Retry same request")
            expect(retry).to_be_enabled()
            assert len(held) == 1
            route, response = held[0]
            route.fulfill(response=response)
            expect(field).to_have_value("Save once during refresh")
            assert len(requests) == 1
            retry.click()
            expect(page.get_by_role("heading", name="Save once during refresh", exact=True)).to_be_visible()
            assert len(requests) == 2 and requests[0] == requests[1]
            saved = client.get(f"/api/workspaces/{wid}/manual-tasks").json()["items"]
            assert len(saved) == 1
