"""Role-scoped readiness in a built browser, independent of Task creation."""
import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_security import grant, secured, signing_key, workspace  # noqa: F401


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_refresh_keeps_keyboard_focus_and_redacts_role_denial(secured, theme, width):
    client, app, token, _ = secured
    wid = workspace(client, token, name="Packing desk")
    admin = {"Authorization": "Bearer " + token()}
    grant(client, token, wid, "reader", "viewer")
    agent = client.post(f"/api/workspaces/{wid}/organization/agents", headers=admin,
                        json={"name": "Packing agent", "role": "Reconcile packages " + "\u05d0\u05d1" * 10})
    assert agent.is_success
    detail = f"/workspaces/{wid}/team/agents/{agent.json()['id']}/configuration"
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            options = {"viewport": {"width": width, "height": 768}, "color_scheme": theme}
            page = browser.new_page(extra_http_headers=admin, **options)
            page.goto(f"{url}/workspaces/{wid}/tasks/new")
            panel = page.get_by_role("region", name="Manual task readiness")
            expect(panel.get_by_text("Ready to continue")).to_be_visible()
            refresh = panel.get_by_role("button", name="Refresh readiness")
            refresh.focus()
            with page.expect_response(lambda r: "/action-readiness?" in r.url) as reply:
                page.keyboard.press("Enter")
            assert reply.value.json()["readiness"] == "ready"
            expect(panel.get_by_text("Ready to continue")).to_be_visible()
            expect(refresh).to_be_focused()
            viewer = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("reader")}, **options)
            with viewer.expect_response(lambda r: "/action-readiness?" in r.url) as denied:
                viewer.goto(url + detail)
            assert [c["code"] for c in denied.value.json()["checks"]] == ["ACTION_NOT_ALLOWED"]
            blocked = viewer.get_by_role("region", name="New assistant reply readiness")
            expect(blocked.get_by_text("Your workspace role does not allow this action.")).to_be_visible()
            expect(blocked.get_by_role("link")).to_have_count(0)
            assert blocked.evaluate("el => el.scrollWidth <= el.clientWidth")
            if capture_dir := os.environ.get("READINESS_CAPTURE"):
                prefix = Path(capture_dir) / f"denied-{width}-{theme}"
                prefix.parent.mkdir(parents=True, exist_ok=True)
                blocked.scroll_into_view_if_needed()
                viewer.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
                prefix.with_suffix(".json").write_text(json.dumps({
                    "route": detail, "role": "viewer", "theme": theme, "viewport": viewer.viewport_size}))


def test_delayed_previous_workspace_readiness_cannot_replace_current_denial(secured):
    client, app, token, _ = secured
    first = workspace(client, token, name="Dispatch")
    second = workspace(client, token, name="Inventory")
    grant(client, token, first, "operator", "editor")
    grant(client, token, second, "operator", "viewer")
    agent = client.post(f"/api/workspaces/{second}/organization/agents",
                        headers={"Authorization": "Bearer " + token()},
                        json={"name": "Packing agent", "role": "Reconcile packages"})
    assert agent.is_success
    detail = f"/workspaces/{second}/team/agents/{agent.json()['id']}/configuration"
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("operator")})
            page.add_init_script("""(() => {
                const original = window.fetch;
                window.fetch = async (...args) => {
                    const response = await original(...args);
                    if (response.url.includes('/workspaces/FIRST/action-readiness?')) {
                        const payload = await response.clone().json();
                        window.heldReadiness = payload.readiness;
                        await new Promise(resolve => { window.releaseReadiness = resolve; });
                    }
                    return response;
                };
            })()""".replace("FIRST", first))
            page.goto(f"{url}/workspaces/{first}/tasks/new")
            page.wait_for_function("window.heldReadiness === 'ready'")
            page.evaluate("""path => {
                history.pushState({}, '', path);
                dispatchEvent(new PopStateEvent('popstate'));
            }""", detail)
            panel = page.get_by_role("region", name="New assistant reply readiness")
            denied = panel.get_by_text("Your workspace role does not allow this action.")
            expect(denied).to_be_visible()
            page.evaluate("""async () => {
                window.releaseReadiness();
                await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            }""")
            expect(denied).to_be_visible()
            expect(page.get_by_text("Ready to continue", exact=True)).to_have_count(0)
