"""Use current membership when selecting a command from an already open menu."""
import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_security import grant, secured, signing_key, workspace  # noqa: F401


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [320, 390, 1366])
def test_command_selection_after_membership_change(secured, theme, width):
    client, app, token, _ = secured
    first = workspace(client, token, name="Inventory")
    second = workspace(client, token, name="Operations")
    for wid in (first, second):
        grant(client, token, wid, "dispatcher", "editor")
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(viewport={"width": width, "height": 768}, color_scheme=theme,
                                    extra_http_headers={"Authorization": "Bearer " + token("dispatcher")})
            page.goto(f"{url}/workspaces/{first}/overview")
            expect(page.get_by_text("editor access", exact=True)).to_be_visible()
            page.goto(f"{url}/workspaces/{second}/overview")
            expect(page.get_by_text("editor access", exact=True)).to_be_visible()
            page.keyboard.press("Control+k")
            menu = page.get_by_role("dialog", name="Find a page or action")
            search = menu.get_by_role("combobox")
            search.fill("Create a task")
            expect(menu.get_by_role("option")).to_have_count(1)
            grant(client, token, second, "dispatcher", "viewer")
            search.press("Enter")
            expect(menu.get_by_role("alert")).to_have_text("This command is no longer available in this workspace.")
            expect(menu.get_by_role("option")).to_have_count(0)
            capture = os.environ.get("COMMAND_CAPTURE_DIR")
            if capture:
                prefix = Path(capture) / f"revoked-{width}-{theme}"
                prefix.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(prefix.with_suffix(".png")), animations="disabled")
                prefix.with_suffix(".json").write_text(json.dumps({
                    "role": "viewer", "viewport": page.viewport_size,
                    "theme": theme, "route": f"/workspaces/{second}/overview"}))
            expect(page).to_have_url(f"{url}/workspaces/{second}/overview")
            page.go_back()
            expect(page).to_have_url(f"{url}/workspaces/{first}/overview")
            expect(page.get_by_text("editor access", exact=True)).to_be_visible()
            expect(menu).to_be_hidden()
            page.keyboard.press("Control+k")
            search.fill("Create a task")
            expect(menu.get_by_role("option")).to_have_count(1)
            search.press("Enter")
            expect(page).to_have_url(f"{url}/workspaces/{first}/tasks/new")
