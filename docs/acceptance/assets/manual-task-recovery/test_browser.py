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


@pytest.mark.parametrize("width,height,theme", [(1366, 768, "dark"), (390, 844, "light"), (320, 740, "dark")])
def test_keyless_workshop_unlocks_only_after_report(tmp_path, width, height, theme):
    """Drive the shipped sample and read back durable state from the Local API."""
    import json
    from demo_workspace import SAMPLES, request, seed_example

    app = create_app(f"sqlite:///{tmp_path}/workshop.db")
    evidence = Path(os.environ.get("LOCAL_JOURNEY_EVIDENCE_DIR", tmp_path)) / "workshop" / f"{width}-{theme}"
    evidence.mkdir(parents=True, exist_ok=True)
    with TestClient(app), serve(app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
        headless=True, executable_path=CHROME
    ) as browser:
        api = origin + "/api"
        seeded = seed_example(api)
        wid, project_id, source_id = seeded
        scope = f"/workspaces/{wid}"
        tasks = scope + "/manual-tasks"
        sample = SAMPLES["workshop"]
        items = request(api, tasks)["items"]
        assert len(items) == 2
        by_title = {item["title"]: item["id"] for item in items}
        review, final = by_title[sample.review[0]], by_title[sample.follow_up[0]]
        page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme,
                                service_workers="block")
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        writes = []
        page.on("request", lambda req: writes.append((req.method, req.url)) if req.method != "GET" else None)
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/")
                   else route.abort("blockedbyclient"))
        start = page.get_by_role("button", name="Start manual work", exact=True)
        snapshots = []

        def observe(label, expected, remaining):
            states = [request(api, tasks + "/" + key) for key in (review, final)]
            assert [item["state"] for item in states] == [expected, "pending"]
            # The read API omits the count at zero. Verify the link itself survives.
            assert states[1].get("unfinished_prerequisites", 0) == remaining
            links = request(api, tasks + "/" + final + "/relationships")["prerequisites"]
            assert [(link["id"], link["reported_done"]) for link in links] == [(review, remaining == 0)]
            # The sample links project tasks without granting discussion access.
            discussion = page.get_by_role("region", name="Human task discussion")
            expect(discussion.get_by_role("alert")).to_have_text("Discussion is unavailable for this task.")
            expect(discussion.locator("form")).to_have_count(0)
            expect(page.get_by_text("Task not found", exact=False)).to_have_count(0)
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.screenshot(path=evidence / (label + ".png"), full_page=True)
            snapshots.append({"step": label, "path": page.url.removeprefix(origin),
                              "review": expected, "waiting_on": remaining, "final": "pending"})

        page.goto(origin + scope + "/tasks", wait_until="networkidle")
        page.locator(f'[data-task-id="{final}"]').click()
        expect(start).to_be_disabled()
        observe("blocked", "pending", 1)
        page.goto(origin + scope + "/tasks", wait_until="networkidle")
        page.locator(f'[data-task-id="{review}"]').press("Enter")
        expect(start).to_be_enabled()
        start.press("Enter")
        report = page.get_by_role("button", name="Report completion", exact=True)
        expect(report).to_be_enabled()
        observe("started", "human_in_progress", 1)
        report.press("Enter")
        note = "Agenda 15/30/15 minutes. Confirm date, time zone and access instructions."
        page.get_by_label("What was completed?").fill(note)
        page.get_by_role("button", name="Save completion report").press("Enter")
        expect(page.get_by_role("button", name="Reopen work", exact=True)).to_be_visible()
        assert seed_example(api) == (wid, project_id, source_id)
        page.goto(origin + scope + "/tasks/" + final, wait_until="networkidle")
        page.reload(wait_until="networkidle")
        expect(start).to_be_enabled()
        observe("unlocked-after-reload", "human_reported_done", 0)
        history = request(api, tasks + "/" + review + "/progress")["items"]
        assert [row["note"] for row in history if row["action"] == "report_done"] == [note]
        assert len(request(api, tasks)["items"]) == 2
        assert writes == [("POST", api + tasks + "/" + review + "/progress")] * 2
        (evidence / "receipt.json").write_text(json.dumps({
            "source": os.getenv("GITHUB_SHA"), "fixture": "workshop", "role": "local operator",
            "viewport": [width, height], "color_scheme": theme, "observations": snapshots,
            "progress_posts": len(writes), "live_model": "NOT_RUN",
        }, indent=2) + "\n", encoding="utf-8")


def gate_output(tmp_path):
    import json
    import subprocess
    root = Path(os.environ.get("LOCAL_JOURNEY_EVIDENCE_DIR", tmp_path)) / "gate-01"
    root.mkdir(exist_ok=True, parents=True)
    (root / "source.json").write_text(json.dumps({
        key: subprocess.check_output(["git", "rev-parse", rev], text=True).strip()
        for key, rev in (("commit", "HEAD"), ("tree", "HEAD^{tree}"))
    }))
    return root


def test_gate01_scoped_checks(tmp_path):
    """Retain the named selections separately from optional integration skips."""
    import subprocess
    import sys
    import xml.etree.ElementTree as ET

    root = gate_output(tmp_path)
    for name, paths in (
        ("plan", ["scripts/tests/test_implementation_plan.py"]),
        ("scope", ["apps/api/tests/test_workspace_overview.py"]),
        ("readiness", ["apps/api/tests/test_action_readiness.py"]),
    ):
        report = root / (name + ".xml")
        subprocess.run([sys.executable, "-m", "pytest", "-q", *paths, "--junitxml", str(report)], check=True)
        cases = ET.parse(report).findall(".//testcase")
        assert cases and all(case.find("skipped") is None for case in cases)


@pytest.mark.parametrize("configured,width,height,theme", [
    (False, 390, 844, "light"), (True, 1366, 768, "dark"),
    (True, 320, 740, "light"), (False, 1024, 768, "dark"),
])
def test_gate01_entry(tmp_path, monkeypatch, configured, width, height, theme):
    import json
    from cryptography.fernet import Fernet
    from demo_workspace import seed_example
    from smoke_workspace_journeys_browser import configure_native_agent

    root = gate_output(tmp_path) / f"{width}-{theme}"
    root.mkdir(exist_ok=True)
    key = tmp_path / "master.key"
    key.write_bytes(Fernet.generate_key())
    key.chmod(0o600)
    monkeypatch.setenv("AGENTIC_COMPANY_PROVIDER_MASTER_KEY_FILE", str(key))
    app = create_app(f"sqlite:///{tmp_path}/entry.db")
    with TestClient(app) as client, serve(app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
        headless=True, executable_path=CHROME
    ) as browser:
        wid, project, _ = seed_example(origin + "/api")
        base = f"/api/workspaces/{wid}"

        class Local:
            @staticmethod
            def request(method, path, body):
                result = client.request(method, path, json=body)
                assert result.is_success, (path, result.status_code)
                return result.json()

        if configured:
            configure_native_agent(Local, wid)
            name = "Synthetic review assistant"
        else:
            name = "Unconfigured reviewer"
            agent = Local.request("POST", base + "/organization/agents", {"name": name, "role": "Review"})
            Local.request("PUT", base + "/assistant/settings", {"agent_id": agent["id"], "expected_version": 0})
        inbox = client.get(base + "/work-inbox?include_summary=true").json()
        assert inbox["summary"]["total"] == len(inbox["items"]) == 2
        page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme,
                                service_workers="block")
        page.set_default_timeout(8000)
        writes, errors = [], []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        def protect(route):
            req = route.request
            if req.method != "GET":
                writes.append((req.method, req.url))
            if req.url.startswith(origin + "/") and (req.method == "GET" or
                    (req.method == "POST" and req.url == origin + base + "/assistant/requests" and len(writes) == 1)):
                route.continue_()
            else:
                route.abort("blockedbyclient")

        page.route("**/*", protect)

        def snap(label):
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.screenshot(path=root / (label + ".png"), full_page=True)

        home = origin + f"/workspaces/{wid}/overview"
        page.goto(home, wait_until="networkidle")
        expect(page.locator(".overview-work-summary summary")).to_contain_text("2 matching tasks in this view")
        snap("home")
        prompt = "Prepare the workshop review."
        ask = page.get_by_role("textbox", name="Ask the Assistant")
        ask.fill(prompt)
        page.locator(".overview-context > summary").press("Enter")
        project_field = page.get_by_label("Project context", exact=True)
        project_field.select_option(project)
        page.locator("input[type=file]").set_input_files({
            "name": "agenda.txt", "mimeType": "text/plain", "buffer": b"Workshop agenda"})
        page.get_by_role("button", name="Continue in Assistant", exact=True).press("Enter")
        message = page.get_by_role("textbox", name="Message the Assistant")
        expect(message).to_have_value(prompt)
        setup = page.get_by_role("button", name="Setup", exact=True)
        if not setup.is_visible():
            toggle = page.locator('button[aria-controls="assistant-context"]:visible').first
            toggle.press("Enter")
        setup.press("Enter")
        expect(page.locator("#assistant-context")).to_contain_text(name)
        snap("setup")
        if page.locator(".assistant-context-mobile").is_visible():
            page.locator(".assistant-context-mobile").press("Enter")
        expect(message).to_have_value(prompt)
        expect(project_field).to_have_value(project)
        expect(page.get_by_role("list", name="Draft attachments")).to_contain_text("agenda.txt")
        page.go_back(wait_until="networkidle")
        expect(ask).to_have_value(prompt)
        expect(page.locator(".overview-context-selection")).to_contain_text("1 attachment")
        assert not writes
        snap("return")

        # Use a fresh, text-only request so that the setup probe cannot upload the private draft.
        page.reload(wait_until="networkidle")
        ask.fill("Review the workshop agenda.")
        page.get_by_role("button", name="Continue in Assistant", exact=True).press("Enter")
        with page.expect_response(lambda r: r.url == origin + base + "/assistant/requests") as response:
            page.get_by_role("button", name="Save request", exact=True).press("Enter")
        receipt = response.value.json()
        cid, tid = receipt["conversation"]["id"], receipt["turn"]["id"]
        check = client.get(base + "/action-readiness", params={
            "action": "assistant_reply", "conversation_id": cid, "turn_id": tid}).json()
        expected = "ready" if configured else "blocked"
        assert check["readiness"] == expected
        indicator = page.get_by_role("region", name="Assistant action readiness")
        expect(indicator).to_have_attribute("data-state", expected)
        confirm = page.get_by_role("button", name="Confirm model request", exact=True)
        if configured:
            expect(confirm).to_be_enabled()
        else:
            expect(confirm).to_have_count(0)
            expect(page.get_by_role("button", name="Check setup again")).to_be_visible()
        snap(expected)
        assert writes == [("POST", origin + base + "/assistant/requests")]
        (root / "result.json").write_text(json.dumps({
            "route": page.url.removeprefix(origin), "entry": home.removeprefix(origin),
            "viewport": [width, height], "theme": theme, "role": "local operator",
            "count": len(inbox["items"]), "state": expected, "draft_retained": True, "dispatches": 0
        }))


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_gate01_chromium_zoom(tmp_path, theme):
    """Use Chromium's tab zoom API rather than CSS resizing or a pinch gesture."""
    import json
    from demo_workspace import seed_example

    root = gate_output(tmp_path)
    ext = tmp_path / "zoom"
    ext.mkdir()
    (ext / "manifest.json").write_text(json.dumps({
        "name": "Local zoom check", "manifest_version": 3, "version": "1.0",
        "host_permissions": ["http://127.0.0.1/*"], "background": {"service_worker": "worker.js"}
    }))
    (ext / "worker.js").write_text("chrome.runtime.onInstalled.addListener(() => {})")
    app = create_app(f"sqlite:///{tmp_path}/zoom.db")
    with TestClient(app), serve(app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch_persistent_context(
        tmp_path / "profile", channel="chromium", headless=True, no_viewport=True, color_scheme=theme,
        args=[f"--disable-extensions-except={ext}", f"--load-extension={ext}", "--window-size=1440,900"]
    ) as context:
        wid, _, _ = seed_example(origin + "/api")
        worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker", timeout=10000)
        page = context.pages[0]
        page.set_default_timeout(10000)
        page.route("**/*", lambda r: r.continue_() if r.request.method == "GET" and
                   r.request.url.startswith(origin + "/") else r.abort("blockedbyclient"))
        page.goto(origin + f"/workspaces/{wid}/overview", wait_until="networkidle")
        before = page.evaluate("innerWidth")
        actual = worker.evaluate("""async () => {
            const [tab] = await chrome.tabs.query({active:true, currentWindow:true})
            await chrome.tabs.setZoom(tab.id, 2)
            return chrome.tabs.getZoom(tab.id)
        }""")
        assert actual == pytest.approx(2)
        page.wait_for_function("width => innerWidth <= width / 2 + 1", arg=before)
        after = page.evaluate("innerWidth")
        for stage in ("home", "assistant"):
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.screenshot(path=root / f"zoom-{theme}-{stage}.png", full_page=True)
            if stage == "home":
                page.get_by_role("textbox", name="Ask the Assistant").fill("Review workshop")
                page.get_by_role("button", name="Continue in Assistant", exact=True).press("Enter")
                expect(page.get_by_role("textbox", name="Message the Assistant")).to_have_value("Review workshop")
        (root / f"zoom-{theme}.json").write_text(json.dumps({"zoom": actual, "before": before, "after": after}))


@pytest.mark.parametrize("width,height", [(1366, 768), (390, 844), (320, 740)])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_inspector_return_and_conflict(tmp_path, width, height, theme):
    """Use seeded tasks with an intercepted two-page projection and a rejected edit."""
    import json
    from urllib.parse import parse_qs, urlparse
    from demo_workspace import seed_example

    app = create_app(f"sqlite:///{tmp_path}/inspector.db")
    root = Path(os.environ.get("LOCAL_JOURNEY_EVIDENCE_DIR", tmp_path)) / "inspector" / f"{width}-{theme}"
    root.mkdir(exist_ok=True, parents=True)
    with TestClient(app) as client, serve(app, DIST) as origin, sync_playwright() as pw, pw.chromium.launch(
        headless=True, executable_path=CHROME
    ) as browser:
        wid, _, _ = seed_example(origin + "/api")
        base = f"/api/workspaces/{wid}"
        home = origin + f"/workspaces/{wid}/tasks"
        collection = client.get(base + "/work-inbox?q=workshop&include_summary=true").json()
        first, second = collection["items"]
        detail = home + "/" + second["id"]
        task = base + "/manual-tasks/" + second["id"]
        original = client.get(task).json()
        page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme,
                                service_workers="block")
        page.set_default_timeout(10000)
        writes, reads, errors, dialogs = [], [], [], []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        def protect(route):
            req = route.request
            url = urlparse(req.url)
            if not req.url.startswith(origin + "/"):
                return route.abort("blockedbyclient")
            if req.method == "GET":
                query = parse_qs(url.query)
                if url.path == base + "/work-inbox" and query.get("q") == ["workshop"]:
                    if query.get("after") == ["second"]:
                        reads.append(2)
                        return route.fulfill(json={"items": [second], "next_cursor": None})
                    reads.append(1)
                    return route.fulfill(json={**collection, "items": [first], "next_cursor": "second"})
                return route.continue_()
            writes.append((req.method, url.path))
            if req.method == "PUT" and url.path == task:
                return route.fulfill(status=409 if len(writes) == 1 else 503, json={"detail": "Synthetic rejection"})
            route.abort("blockedbyclient")

        def confirm(dialog):
            dialogs.append(dialog.message)
            if len(dialogs) == 1:
                dialog.dismiss()
            else:
                dialog.accept()

        def capture(label):
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.screenshot(path=root / (label + ".png"), full_page=True)

        page.route("**/*", protect)
        page.on("dialog", confirm)
        page.goto(home, wait_until="networkidle")
        search = page.locator(".work-inbox-filters input[type=search]")
        search.fill("workshop")
        search.press("Enter")
        page.get_by_role("button", name="Load more work").press("Enter")
        page.get_by_role("button", name="Board", exact=True).press("Enter")
        row = page.locator(f'.work-board [data-task-id="{second["id"]}"]')
        row.focus()
        row.press("Enter")
        expect(page).to_have_url(detail)
        expect(page.get_by_role("heading", name=second["title"], exact=True)).to_be_visible()
        edit = page.get_by_role("button", name="Edit task", exact=True)
        title = page.locator(".manual-task-edit input[id$='-title']")
        save = page.get_by_role("button", name="Save changes", exact=True)
        alert = page.locator(".manual-task-edit [role=alert]")
        for index, label in enumerate(("conflict", "temporary")):
            edit.press("Enter")
            title.fill("Keep my workshop edits")
            save.press("Enter")
            expect(alert).to_be_focused()
            expect(title).to_have_value("Keep my workshop edits")
            if index == 0:
                expect(save).to_be_disabled()
                page.keyboard.press("Escape")
                expect(title).to_have_value("Keep my workshop edits")
            else:
                expect(save).to_be_enabled()
            capture(label)
            if index == 0:
                page.get_by_role("button", name="Reload saved task").press("Enter")
                expect(edit).to_be_visible()
        page.keyboard.press("Escape")
        expect(page).to_have_url(home)
        expect(row).to_be_focused()
        expect(row).to_be_in_viewport()
        expect(search).to_have_value("workshop")
        expect(page.locator(".work-board .work-inbox-row")).to_have_count(2)
        # An inline inspector keeps the mounted queue. Reconstructing the queue
        # on return is also valid, but it must include the same second page.
        assert reads in ([1, 2], [1, 2, 1, 2])
        assert len(dialogs) == 3 and writes == [("PUT", task)] * 2
        assert client.get(task).json()["title"] == original["title"]
        capture("restored")
        if width >= 1120:
            row.press("Enter")
            expect(page).to_have_url(detail)
            search.fill("no-results-in-this-workshop")
            search.press("Enter")
            expect(page.get_by_role("heading", name="No matching tasks", exact=True)).to_be_visible()
            expect(page.get_by_role("heading", name=second["title"], exact=True)).to_be_visible()
            page.get_by_role("link", name="Back to work", exact=False).press("Enter")
            expect(page).to_have_url(home)
            expect(search).to_have_value("no-results-in-this-workshop")
            expect(row).to_have_count(0)
            capture("changed-filter")
        page.goto(detail, wait_until="networkidle")
        expect(page.get_by_role("heading", name=second["title"], exact=True)).to_be_visible()
        page.goto(home + "/" + str(uuid4()), wait_until="networkidle")
        expect(page.locator(".manual-tasks > [role=alert]")).to_be_visible()
        expect(page.locator(".manual-task-list")).to_have_count(0)
        capture("missing")
        (root / "result.json").write_text(json.dumps({
            "entry": home.removeprefix(origin), "detail": detail.removeprefix(origin),
            "missing": page.url.removeprefix(origin), "pages": reads,
            "viewport": [width, height], "theme": theme, "forwarded_writes": 0
        }))
