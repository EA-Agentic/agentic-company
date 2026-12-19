"""Loopback built React discussion checks. All API responses are intercepted."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlparse
from uuid import UUID

from playwright.sync_api import expect, sync_playwright
from smoke_task_document_browser import MISSION_KEY, PREFIX, Preview
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records
from ux1_responsive_fixtures import TASK, STAMP, install

SECOND = "c745f011-7cbf-4108-8320-8284b722780d"
COMMENT = "ef49a326-9ec8-49ef-a6af-1c4bcfede183"
ARTIFACT = "e0b98ef3-51f7-451a-b716-03e39125fe5d"
DISCUSSION = f"tasks/{TASK}/discussion"
BODY = "Check <em data-post>human</em> · " + "\u0645\u062a\u0646" * 50


def run(browser, url, width, height, theme, output):
    page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme)
    page.set_default_timeout(7000)
    errors, writes = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    data = recovery_records()
    data["capabilities"]["operations"] = [
        {"method": "POST", "route": "/api/workspaces/{wid}/tasks/{tid}/discussion"},
        {"method": "PUT", "route": "/api/workspaces/{wid}/tasks/{tid}/discussion/{cid}"}]
    data[MISSION_KEY+"/tasks/"+TASK+"/native-run"] = None
    data[MISSION_KEY+"/tasks/"+TASK+"/interactions"] = []
    data["work-inbox/"+TASK+"/tags"] = {"tags": []}
    unexpected = install(page, WORKSPACE, records=data)
    rows, held = [], []
    mode = "ready"
    row = dict(id=COMMENT, body=BODY, author_name="Casey", author_is_current_user=True, version=1,
               created_at=STAMP, updated_at=STAMP, tombstone=False, reference_unavailable=False,
               artifact=dict(id=ARTIFACT, filename="Report.txt", sha256="d"*64))

    def handle(route):
        req = route.request
        parsed = urlparse(req.url)
        path = parsed.path.removeprefix(PREFIX)
        second_prefix = f"/api/workspaces/{SECOND}/"
        if parsed.path == "/api/workspaces":
            route.fulfill(json=[dict(id=wid, name=name, blueprint_id="fixture-company", created_at=STAMP)
                               for wid, name in [(WORKSPACE, "First studio"), (SECOND, "Second studio")]])
        elif parsed.path.startswith(second_prefix) and req.method == "GET":
            key = parsed.path.removeprefix(second_prefix)
            if key == DISCUSSION:
                route.fulfill(json=dict(items=[], next_cursor=None))
            elif key in data:
                route.fulfill(content_type="application/json", body=json.dumps(data[key]).replace(WORKSPACE, SECOND))
            else:
                route.fallback()
        elif path == DISCUSSION and req.method == "GET":
            if mode == "slow":
                held.append(route)
            elif mode == "deny":
                route.fulfill(status=403, json={"detail": "Denied"})
            elif parsed.query:
                assert parse_qs(parsed.query) == {"after": ["cursor+1/="]}
                route.fulfill(json=dict(items=[dict(row, id=ARTIFACT, author_is_current_user=False,
                                                   body="Earlier note")], next_cursor=None))
            else:
                route.fulfill(json=dict(items=rows, next_cursor="cursor+1/=" if rows else None))
        elif path == DISCUSSION and req.method == "POST":
            body = req.post_data_json
            UUID(body["request_id"])
            assert body["body"] == BODY and body["artifact_id"] == ARTIFACT
            writes.append(body)
            if len(writes) == 1:
                route.abort()
            else:
                assert body == writes[0]
                rows[:] = [row]
                route.fulfill(status=201, json=row)
        elif path == DISCUSSION+"/"+COMMENT and req.method == "PUT":
            body = req.post_data_json
            assert body["expected_version"] == 1 and body["body"] == "Keep this draft"
            writes.append(body)
            row.update(body="Concurrent edit", version=2, artifact=None, reference_unavailable=True)
            route.fulfill(status=409, json={"detail": "Comment changed or removed"})
        else:
            route.fallback()

    page.route("**/api/**", handle)
    target = url + "/workspaces/" + WORKSPACE + "/" + MISSION_KEY + "/tasks/" + TASK
    page.goto(target)
    activity = page.get_by_role("button", name="Activity", exact=True)
    evidence = page.get_by_role("button", name="Evidence", exact=True)
    activity.press("Enter")
    panel = page.get_by_role("region", name="Human task discussion")
    body = panel.get_by_label("Add a human comment")
    submit = panel.get_by_role("button", name="Post comment", exact=True)

    def capture(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), name
        expect(page).to_have_url(target)
        page.screenshot(path=output / f"{width}-{theme}-{name}.png")

    expect(panel).to_contain_text("No comments on this Task yet")
    body.fill(BODY)
    panel.get_by_label("Shared artifact ID").fill(ARTIFACT)
    submit.evaluate("(el) => {el.click(); el.click()}")
    expect(panel).to_contain_text("outcome may be unknown")
    assert len(writes) == 1
    evidence.press("Enter")
    expect(panel).to_have_count(0)
    activity.press("Enter")
    expect(body).to_have_value(BODY)
    expect(submit).to_be_enabled()
    submit.press("Enter")
    expect(panel.get_by_role("heading", name="Discussion")).to_be_focused()
    expect(panel).to_contain_text("Casey (you)")
    expect(panel).to_contain_text("Human comment saved")
    expect(panel.locator("[data-post]")).to_have_count(0)
    expect(panel.get_by_role("link", name="Report.txt")).to_have_attribute(
        "href", PREFIX+"artifacts/"+ARTIFACT+"/content")
    capture("posted")
    panel.get_by_role("button", name="Older comments").press("Enter")
    expect(panel).to_contain_text("Earlier note")
    expect(panel.get_by_role("button", name="Edit", exact=True)).to_have_count(0)
    panel.get_by_role("button", name="Newer comments").press("Enter")
    panel.get_by_role("button", name="Edit", exact=True).press("Enter")
    edit = panel.get_by_label("Edit your comment")
    expect(edit).to_be_focused()
    edit.fill("Keep this draft")
    save = panel.get_by_role("button", name="Save revision")
    save.press("Enter")
    expect(panel).to_contain_text("Concurrent edit")
    expect(panel).to_contain_text("Linked artifact no longer available")
    expect(panel.get_by_role("link")).to_have_count(0)
    expect(edit).to_have_value("Keep this draft")
    expect(panel.get_by_label("Shared artifact ID")).to_have_value("")
    expect(save).to_be_disabled()
    capture("conflict")
    panel.get_by_role("button", name="Cancel edit").press("Enter")
    body.fill("Private draft")
    mode = "slow"
    panel.get_by_role("button", name="Refresh discussion").click()
    expect(panel).to_contain_text("Loading discussion")
    evidence.press("Enter")
    expect(panel).to_have_count(0)
    assert len(held) == 1
    held.pop().fulfill(json=dict(items=[dict(row, body="Late content")], next_cursor=None))
    mode = "deny"
    activity.press("Enter")
    expect(panel).to_contain_text("Permission denied")
    expect(panel.get_by_role("textbox")).to_have_count(0)
    expect(panel).not_to_contain_text("Late content")
    mode = "ready"
    panel.get_by_role("button", name="Refresh discussion").click()
    expect(body).to_have_value("")
    body.fill("First workspace only")
    # Keep the JS context alive. A full reload would erase all memory drafts.
    page.evaluate("""next => {
        history.pushState({}, "", next)
        dispatchEvent(new PopStateEvent("popstate"))
    }""", target.replace(WORKSPACE, SECOND))
    activity.press("Enter")
    expect(panel).to_contain_text("No comments on this Task yet")
    expect(body).to_have_value("")
    expect(panel).not_to_contain_text("Concurrent edit")
    page.go_back()
    expect(page).to_have_url(target)
    activity.press("Enter")
    expect(panel).to_contain_text("Concurrent edit")
    data["capabilities"].update(edit=False, review=False, role="viewer", operations=[])
    page.evaluate("window.dispatchEvent(new Event('agentic_company:permissions-refresh'))")
    activity.press("Enter")
    expect(panel).to_contain_text("Concurrent edit")
    expect(panel.get_by_role("textbox")).to_have_count(0)
    expect(panel.get_by_role("button", name="Edit", exact=True)).to_have_count(0)
    capture("viewer")
    assert not errors and not unexpected, (errors, unexpected)
    assert len(writes) == 3
    page.close()
    return dict(width=width, height=height, theme=theme, attempts=3, distinct_creates=1, stale_edits=1, status="PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--chrome", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (args.dist / "index.html").is_file() or not args.chrome.is_file():
        parser.error("Provide the production Web build and installed Chromium executable")
    args.output.mkdir(parents=True, exist_ok=True)
    handler = partial(Preview, directory=str(args.dist.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base_url = f"http://127.0.0.1:{server.server_port}"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=args.chrome, headless=True,
                                                       args=["--no-sandbox"])
                results = [run(browser, base_url, width, height, theme, args.output)
                           for width, height in ((1366, 768), (390, 844), (320, 740)) for theme in ("light", "dark")]
                report = {"browser": browser.version, "cases": results}
                (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
