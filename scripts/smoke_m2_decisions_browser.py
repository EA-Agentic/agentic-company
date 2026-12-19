"""UX-16. Built SPA, synthetic reads and intercepted decisions only."""

import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import UUID

from playwright.sync_api import expect, sync_playwright

from smoke_workspace_recovery_browser import (
    MISSION, TASK, WORKSPACE, install, preview_origin, recovery_records,
)


def check(browser, base, output, width, height, theme):
    directory = output / f"{width}-{theme}"
    directory.mkdir(parents=True, exist_ok=True)
    records = recovery_records()
    records["capabilities"]["operations"] = [
        {"method": "POST", "route": "/api/workspaces/{workspace_id}/missions/{mission_id}/tasks/{task_id}/review"}
    ]
    records[f"missions/{MISSION}/tasks/{TASK}/native-run"] = None
    task = records[f"missions/{MISSION}/tasks"][0]
    target, other = records["reviews"]["items"]
    target["title"] = "Source review · " + "SKU" * 30 + " · \u0628\u0631\u0631\u0633\u06cc 42"
    task["title"] = target["title"]
    items = [dict(other, task_id=str(UUID(int=i + 1)), title=f"Other advice {i}") for i in range(100)] + [target]
    context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme, service_workers="block")
    page = context.new_page()
    page.set_default_timeout(6000)
    unexpected = install(page, WORKSPACE, records=records, workspace_name="Review studio")
    page.on("pageerror", lambda error: unexpected.append(str(error)))
    root = f"/api/workspaces/{WORKSPACE}"
    writes, offsets, protected = [], [], []
    for suffix in ("patch-draft/accept", "execution/review"):
        records["capabilities"]["operations"].append(
            {"method": "POST", "route": "/api/workspaces/{workspace_id}/missions/{mission_id}/" + suffix}
        )
    proposal = dict(id="proposal-1", workspace_id=WORKSPACE, mission_id=MISSION, worktree_id="tree-1",
                    file_path="src/example.py", state="proposed", phase="model", attempts=1, error_code=None,
                    preimage_sha256="a"*64, proposed_sha256="b"*64, original="value = 1", replacement="value = 2",
                    rationale="Update one constant", suggested_tests=["Validate the resulting value."])
    execution = dict(id="exec-2", workspace_id=WORKSPACE, mission_id=MISSION, worktree_id="tree-1",
                     state="review_ready", control_version=9, attempts=1, error_code=None, file_path="src/example.py",
                     expected_sha256="a"*64, replacement_sha256="c"*64, evidence_sha256="d"*64,
                     evidence=dict(before_sha256="a"*64, after_sha256="c"*64, file_path="src/example.py"))
    forbidden = archived = False
    note = "Please cite the source for each result."

    def intercept(route):
        req = route.request
        url = urlparse(req.url)
        if url.netloc != urlparse(base).netloc or url.scheme != urlparse(base).scheme:
            unexpected.append(req.url)
            return route.abort()
        if archived and req.method == "GET" and url.path == "/api/workspaces":
            return route.fulfill(json=[dict(id=WORKSPACE, name="Review studio", blueprint_id="fixture-company",
                                            description="", created_at="2026-01-01T10:00:00Z",
                                            archived_at="2026-02-01T10:00:00Z")])
        if req.method == "GET" and len(writes) == 4 and not archived and url.path == root + f"/missions/{MISSION}/tasks":
            return route.fulfill(status=403, json={"detail": "Task no longer accessible"})
        if req.method == "GET" and url.path == root + "/reviews":
            if forbidden:
                return route.fulfill(status=403, json={"detail": "Denied"})
            offset = int(parse_qs(url.query)["offset"][0])
            offsets.append(offset)
            return route.fulfill(json=dict(items=items[offset:offset+100], total=len(items), offset=offset,
                                           truncated=offset+100 < len(items), release_ready=False))
        if req.method == "POST" and url.path == root + f"/missions/{MISSION}/tasks/{TASK}/review":
            writes.append(req.post_data_json)
            if len(writes) == 1:
                return route.fulfill(status=503, json={"detail": "No receipt available"})
            if len(writes) == 2:
                target["task_version"] = task["version"] = 4
                return route.fulfill(status=409, json={"detail": "Task version changed"})
            if len(writes) >= 4:
                records["capabilities"].update(role="viewer", edit=False, review=False, operations=[])
                return route.fulfill(status=403, json={"detail": "Access changed"})
            items.pop()
            task.update(state="needs_changes", review_note=note)
            return route.fulfill(json=task)
        if req.method == "POST" and url.path == root + f"/missions/{MISSION}/patch-draft/accept":
            protected.append(req.post_data_json)
            proposal.update(id="proposal-2", proposed_sha256="c"*64, replacement="value = 3")
            return route.fulfill(status=409, json={"detail": "Proposal changed"})
        if req.method == "POST" and url.path == root + f"/missions/{MISSION}/execution/review":
            protected.append(req.post_data_json)
            execution.update(control_version=10, evidence_sha256="e"*64, replacement_sha256="f"*64,
                             evidence=dict(after_sha256="f"*64))
            return route.fulfill(status=409, json={"detail": "Execution evidence changed"})
        if req.method != "GET":
            unexpected.append(req.method + " " + req.url)
            return route.abort()
        return route.fallback() if url.path.startswith("/api/") else route.continue_()

    page.route("**/*", intercept)
    context.route("**/*", lambda route: (unexpected.append(route.request.url), route.abort()))
    page.route_web_socket("**/*", lambda socket: (unexpected.append(socket.url), socket.close()))

    def capture(label):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), label
        page.screenshot(path=directory / f"{label}.png", animations="disabled")

    try:
        page.goto(f"{base}/workspaces/{WORKSPACE}/reviews")
        page.get_by_role("button", name="Next reviews").press("Enter")
        summary = page.locator(".review-inbox-count")
        row = page.locator(".review-item").filter(has_text="Source review")
        expect(summary).to_have_text("Showing 101–101 of 101")
        expect(summary).to_be_focused()
        row.focus()
        capture("second-page")
        row.press("Enter")
        decision = page.get_by_label("Decision for this exact evidence")
        expect(decision).to_be_visible()
        assert f"/tasks/{TASK}?review=task&revision=3#task-review-{TASK}" in page.url
        back = page.locator("a.workspace-back-link").filter(has_text="Decisions")
        back.click()
        expect(row).to_be_focused()
        assert offsets[-1] == 100
        row.press("Enter")
        field = page.get_by_label("Review note")
        action = page.get_by_role("button", name="Request changes to this advice")
        decision.select_option("changes_required")
        field.fill(note)
        expect(action).to_be_enabled()
        action.evaluate("(button) => { button.click(); button.click(); }")
        expect(page.get_by_text("No receipt available", exact=False).first).to_be_visible()
        expect(field).to_have_value(note)
        expect(decision).to_have_value("changes_required")
        expect(action).to_be_disabled()
        assert len(writes) == 1
        capture("failure")
        page.get_by_role("button", name="Refresh Tasks", exact=True).press("Enter")
        expect(action).to_be_enabled()
        action.press("Enter")
        expect(page.get_by_text("Task version changed", exact=False).first).to_be_visible()
        expect(field).to_have_value(note)
        expect(decision).to_have_value("")
        current = page.get_by_role("link", name="Open current version for a new decision")
        expect(current).to_be_visible()
        current.focus()
        capture("conflict")
        assert "revision=4" in current.get_attribute("href")
        back.click()
        expect(summary).to_be_focused()
        expect(page.get_by_text("The previous revision", exact=False)).to_be_visible()
        expect(row).to_contain_text("Task v4")
        row.press("Enter")
        expect(field).to_have_value("")
        assert "revision=4" in page.url
        decision.select_option("changes_required")
        field.fill(note)
        field.press("Tab")
        expect(action).to_be_focused()
        action.press("Enter")
        expect(page.get_by_text("Recorded review feedback", exact=True)).to_be_visible()
        assert writes == [dict(decision="changes_required", expected_version=v, note=note) for v in (3, 3, 4)]
        back.click()
        expect(summary).to_have_text("Showing 1–100 of 100")
        expect(summary).to_be_focused()
        expect(page.get_by_text("The previous revision", exact=False)).to_be_visible()
        assert offsets[-2:] == [100, 0]
        capture("removed")
        # No authorization may carry from a reviewed proposal to a replacement.
        records[f"missions/{MISSION}/patch-draft"] = proposal
        items[:] = [dict(kind="patch", state="proposed", mission_id=MISSION, task_id=None, review_id="proposal-1",
                         title="src/example.py", evidence_sha256="b"*64)]
        page.get_by_role("button", name="Refresh reviews").click()
        page.get_by_role("link", name="Review code proposal").press("Enter")
        reviewed = page.get_by_role("checkbox", name="I reviewed the original and proposed code")
        reviewed.check()
        apply = page.get_by_role("button", name="Apply reviewed change")
        apply.press("Enter")
        expect(page.get_by_text("Proposal changed", exact=False)).to_be_visible()
        expect(reviewed).not_to_be_checked()
        expect(apply).to_be_disabled()
        page.get_by_role("button", name="Refresh code options").press("Enter")
        expect(current).to_be_visible()
        reviewed.check()
        expect(apply).to_be_disabled()
        current.focus()
        capture("patch-review")
        assert protected == [dict(proposal_id="proposal-1", expected_proposal_sha256="b"*64, confirm=True)]
        records[f"missions/{MISSION}/execution"] = execution
        records["missions"][0]["state"] = "review_ready"
        items[:] = [dict(kind="execution", state="review_ready", mission_id=MISSION, task_id=None,
                         review_id=MISSION, title="Inspect delivery", evidence_sha256="c"*64)]
        page.goto(f"{base}/workspaces/{WORKSPACE}/reviews")
        page.get_by_role("link", name="Review execution evidence").press("Enter")
        choice = page.get_by_label("Decision for this execution", exact=True)
        choice.select_option("accepted")
        reason = page.get_by_label("Review note (required)", exact=True)
        reason.fill(note)
        submit = page.get_by_role("button", name="Accept this execution evidence", exact=True)
        submit.press("Enter")
        expect(page.get_by_text("Execution evidence changed", exact=False)).to_be_visible()
        expect(reason).to_have_value(note)
        expect(choice).to_have_value("")
        expect(current).to_be_visible()
        current.focus()
        capture("execution-review")
        assert len(protected) == 2 and protected[1] == dict(
            decision="accepted", note=note, execution_id="exec-2", expected_control_version=9,
            expected_evidence_sha256="d"*64)
        back.click()
        expect(page.locator(".review-items")).to_be_visible()
        forbidden = True
        page.get_by_role("button", name="Refresh reviews").click()
        expect(page.locator(".review-items")).to_have_count(0)
        expect(page.locator(".review-inbox button")).to_be_enabled()
        expect(summary).to_have_count(0)
        expect(page.locator(".review-inbox")).to_contain_text("This section is unavailable for your access.")
        capture("denied")
        forbidden = False
        task.update(state="review_ready", review_note=None, version=5)
        target.update(task_version=5)
        items[:] = [target]
        detail = f"{base}/workspaces/{WORKSPACE}/missions/{MISSION}/tasks/{TASK}?review=task"
        for query in ("", "&revision=5&revision=6"):
            page.goto(detail + query + "#task-review-" + TASK)
            expect(current).to_be_visible()
            decision.select_option("changes_required")
            field.fill(note)
            expect(action).to_be_disabled()
        page.goto(f"{base}/workspaces/{WORKSPACE}/reviews")
        row.click()
        decision.select_option("changes_required")
        field.fill(note)
        action.click()
        expect(page.get_by_text("Permission denied.", exact=False).first).to_be_visible()
        expect(field).to_have_count(0)
        expect(page.locator(".mission-task-card")).to_have_count(0)
        capture("revoked")
        assert len(writes) == 4 and writes[-1] == dict(expected_version=5, decision="changes_required", note=note)
        archived = True
        page.goto(f"{base}/workspaces/{WORKSPACE}/reviews")
        expect(page.get_by_text("Archived workspace.", exact=False).first).to_be_visible()
        row.click()
        expect(page.get_by_text("Reviewing Task version 5", exact=False)).to_be_visible()
        expect(page.locator(".mission-task-actions button").filter(has_not_text="Refresh Task and native Run")).to_have_count(0)
        capture("archived-viewer")
        assert not unexpected, unexpected
        return dict(width=width, height=height, theme=theme, offsets=offsets, intercepted=writes+protected, forwarded_writes=0)
    finally:
        if unexpected:
            print("Unexpected", unexpected)
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chrome")
    args = parser.parse_args()
    preview_origin(args.base_url)
    with sync_playwright() as pw, pw.chromium.launch(executable_path=args.chrome) as chromium:
        cases = [check(chromium, args.base_url.rstrip("/"), args.output, w, h, theme)
                 for w, h in ((1366, 768), (390, 844), (320, 740)) for theme in ("light", "dark")]
        (args.output / "decisions.json").write_text(json.dumps(cases, indent=2))
        print(f"UX-16 synthetic queue journeys passed: {len(cases)}")
