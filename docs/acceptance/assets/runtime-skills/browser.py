"""Inspect, preview, activate and roll back real releases through Settings."""
import os
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from playwright.sync_api import sync_playwright
from test_config_runtime_activation import checked, published
from test_skills import MANIFEST, activate, close, evaluate, propose, start

serve = run_path("docs/acceptance/assets/contract-clarification/browser.py")["serve"]


def check(directory, width, theme):
    client, _, wid, skills = start(directory)
    try:
        repo = f"/api/workspaces/{wid}/version-control"
        checked(client.post(repo + "/initialize", json={"request_id": str(uuid4())}))
        initial = checked(propose(client, skills))
        checked(evaluate(client, skills, initial))
        checked(activate(client, skills, initial))
        replacement = checked(propose(client, skills, {**MANIFEST, "instructions":
            MANIFEST["instructions"] + " Identify the changed inputs."}, version=1))
        checked(evaluate(client, skills, replacement))
        for tag, revision in (("baseline", initial), ("replacement", replacement)):
            published(client, repo, wid, tag, [revision])
        with patch.dict(os.environ, {"AGENTIC_COMPANY_RUNTIME_ACTIVATION_WORKSPACE": wid}), \
                serve(client.app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": width, "height": 844})
                page.add_init_script(f"localStorage.setItem('agentic-company:appearance', '{theme}')")
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(f"{url}/workspaces/{wid}/settings")
                page.get_by_text("Native configuration version control", exact=True).click()
                page.get_by_role("button", name="Load releases").click()
                for generation, tag, revision in ((1, "baseline", initial), (2, "replacement", replacement),
                                                   (3, "baseline", initial)):
                    item = page.get_by_role("listitem").filter(has_text=tag).filter(
                        has=page.get_by_role("button", name="Inspect release"))
                    item.get_by_role("button", name="Inspect release").click()
                    page.get_by_role("button", name="Preview workspace activation").click()
                    page.get_by_role("button", name="Apply reviewed Skill revisions to workspace").click()
                    page.get_by_text(f"Workspace runtime generation {generation} recorded for {tag}.", exact=True).wait_for()
                    current = checked(client.get(skills + "/" + initial["slug"] + "/active"))
                    assert current["revision_id"] == revision["id"]
                assert page.locator("html").get_attribute("data-appearance") == theme
                assert not errors, errors
                assert not page.evaluate("document.documentElement.scrollWidth > innerWidth")
        print(f"PASS {width}px {theme}: reviewed baseline, replacement and rollback with native pointer readback")
    finally:
        close(client)


if __name__ == "__main__":
    for width in (390, 1280):
        for theme in ("light", "dark"):
            with TemporaryDirectory() as directory:
                check(Path(directory), width, theme)
