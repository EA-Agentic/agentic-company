"""Follow a materialized Mission Task through the production routing shell."""
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from test_mission_tasks import approve, close, setup


def test_nested_mission_task_history(tmp_path):
    client, engine, _, wid, mid, endpoint, _ = setup(tmp_path, steps=["Verify the shipping manifest"])
    try:
        approve(client, endpoint)
        result = client.post(endpoint + "/from-plan", json={"confirm": True})
        assert result.status_code == 201, result.text
        task = result.json()[0]
        with serve(client.app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": 390, "height": 768})
                mission = f"{url}/workspaces/{wid}/missions/{mid}"
                page.goto(mission)
                task_url = mission + "/tasks/" + task["id"]
                link = page.locator(f'a[href$="/tasks/{task["id"]}"]').first
                link.click()
                expect(page).to_have_url(task_url)
                expect(page.get_by_role("heading", name="Task details", exact=True)).to_be_visible()
                page.reload()
                expect(page.get_by_role("heading", name="Task details", exact=True)).to_be_visible()
                page.go_back()
                expect(page).to_have_url(mission)
                expect(page.get_by_role("heading", name="Mission details", exact=True)).to_be_visible()
    finally:
        close(client, engine)
