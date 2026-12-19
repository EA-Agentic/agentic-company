"""UX-19 exact Knowledge journeys. Intercept all reads and writes in the built SPA."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

from smoke_workspace_recovery_browser import WORKSPACE, preview_origin, recovery_records
from ux1_responsive_fixtures import SOURCE, install


def check(browser, base, output, width, height, theme):
    folder = output / f"{width}-{theme}"
    folder.mkdir(parents=True, exist_ok=True)
    records = recovery_records()
    key = f"knowledge/sources/{SOURCE}"
    source = records[key]
    old = "Pinned 2026 stock audit."
    quote = "Warehouse safety checklist"
    body = quote + " · " + "SKU" * 60 + " \u0628\u0631\u0631\u0633\u06cc"
    digest = hashlib.sha256(body.encode()).hexdigest()
    source.update(title="Stock audit · " + "inventory-" * 8, version=7, content_revision=2,
                  current_revision=2, owner_is_current_user=True, visibility="private", format="text",
                  content=body, content_sha256=digest)
    records[key + "/revisions/2"] = dict(source)
    records[key + "/revisions/1"] = dict(source, content_revision=1, content=old,
                                          content_sha256=hashlib.sha256(old.encode()).hexdigest())
    records["knowledge/import-jobs"] = {"items": [dict(id="import-1", title="audit.pdf",
                                                        state="failed", error_code="IMPORT_PARSE_FAILED")]}
    records["capabilities"]["operations"] = [
        {"method": "POST", "route": "/api/workspaces/{workspace_id}/" + path}
        for path in ("knowledge/sources/{source_id}/revisions", "knowledge/citations/verify", "context-preview")
    ]
    hit = dict(source_id=SOURCE, source_title=source["title"], revision=2, quote=quote,
               snippet=body, content_sha256=digest, start=0, end=len(quote))
    context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme, service_workers="block")
    page = context.new_page()
    page.set_default_timeout(7000)
    unexpected = install(page, WORKSPACE, records=records, workspace_name="Inventory")
    page.on("pageerror", lambda error: unexpected.append(str(error)))
    root = f"/api/workspaces/{WORKSPACE}/"
    posts = []
    state = "current"
    draft = "Unsaved note " + "draft-" * 40

    def intercept(route):
        req = route.request
        url = urlparse(req.url)
        if url.netloc != urlparse(base).netloc or url.scheme != urlparse(base).scheme:
            unexpected.append(req.url)
            return route.abort()
        if req.method == "GET":
            if url.path == root + "knowledge/search":
                return route.fulfill(json={"items": [hit] if parse_qs(url.query)["q"] == ["stock"] else []})
            if state == "archived" and url.path == "/api/workspaces":
                return route.fulfill(json=[dict(id=WORKSPACE, name="Inventory", blueprint_id="fixture-company",
                                                created_at="2026-01-01T10:00:00Z", archived_at="2026-01-02T10:00:00Z")])
            if url.path == root + key + "/revisions/2":
                if state == "forbidden":
                    return route.fulfill(status=403, json={"detail": "Denied"})
                if state == "wrong":
                    return route.fulfill(json=dict(source, content="Wrong revision leaked"))
            return route.fallback() if url.path.startswith("/api/") else route.continue_()
        if req.method == "POST":
            posts.append(url.path)
            data = req.post_data_json
            if url.path == root + "knowledge/citations/verify":
                assert data["source_id"] == SOURCE and data["revision"] == 2 and data["quote"] == quote
                if state == "stale":
                    return route.fulfill(status=409, json={"detail": "Revision changed"})
                return route.fulfill(json=dict(hit, verified=True))
            if url.path == root + "context-preview":
                return route.fulfill(json=dict(items=[dict(kind="knowledge_quote", source_id=SOURCE,
                                                           revision=2, content_sha256=digest, text=quote)]))
            if url.path == root + key + "/revisions":
                assert data["expected_version"] == 7 and data["content"] == draft
                source.update(version=8, current_revision=3, content_revision=3, content="Another editor saved this.")
                return route.fulfill(status=409, json={"detail": "Source changed"})
        unexpected.append(req.method + " " + req.url)
        return route.abort()

    page.route("**/*", intercept)
    context.route("**/*", lambda route: (unexpected.append(route.request.url), route.abort()))
    page.route_web_socket("**/*", lambda socket: (unexpected.append(socket.url), socket.close()))

    def capture(label):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), label
        page.screenshot(path=folder / f"{label}.png", animations="disabled")

    try:
        index = f"{base}/workspaces/{WORKSPACE}/knowledge"
        page.goto(index)
        search = page.get_by_label("Search knowledge")
        search.fill("missing")
        search.press("Enter")
        expect(page.get_by_text("No matching sources found.")).to_be_visible()
        page.get_by_text("Import activity", exact=True).click()
        expect(page.get_by_text("could not be converted", exact=False)).to_be_visible()
        capture("failed-import")
        search.fill("stock")
        search.press("Enter")
        page.get_by_role("button", name="Preview reference").click()
        expect(page.locator(".knowledge-preview")).to_contain_text(quote)
        hit_button = page.locator(".knowledge-search-results button").first
        hit_button.press("Enter")
        title = page.get_by_role("heading", name="Stock audit")
        expect(title).to_be_focused()
        assert page.url == index + "/" + SOURCE + "/2"
        capture("opened")
        page.get_by_role("button", name="Back to sources").click()
        expect(hit_button).to_be_focused()
        expect(search).to_have_value("stock")
        state = "stale"
        hit_button.press("Enter")
        expect(page.get_by_text("This source or quote changed.", exact=False)).to_be_visible()
        expect(page.locator(".knowledge-preview, .knowledge-search-results")).to_have_count(0)
        state = "current"
        page.goto(index + "/" + SOURCE + "/1")
        text = page.locator(".knowledge-source-text")
        expect(text).to_have_text(old)
        expect(page.get_by_role("button", name="Export JSON")).to_be_disabled()
        capture("pinned")
        page.get_by_label("View revision").select_option("2")
        edit = page.get_by_label("New revision")
        expect(text).to_have_text(body)
        edit.fill(draft)
        save = page.get_by_role("button", name="Save new revision")
        save.click()
        compare = page.get_by_role("button", name="Compare with current revision")
        expect(compare).to_be_visible()
        expect(edit).to_have_value(draft)
        expect(save).to_be_disabled()
        compare.click()
        expect(text).to_have_text("Another editor saved this.")
        page.get_by_text("Unsaved draft from revision 2").click()
        expect(page.get_by_text(draft, exact=True)).to_be_visible()
        expect(save).to_be_disabled()
        capture("compare")
        state = "wrong"
        page.goto(index + "/" + SOURCE + "/2")
        expect(page.get_by_text("The response did not match", exact=False)).to_be_visible()
        expect(text).to_have_count(0)
        state = "forbidden"
        page.get_by_role("button", name="Refresh", exact=True).click()
        expect(page.get_by_text("This source or revision is unavailable", exact=False)).to_be_visible()
        expect(text).to_have_count(0)
        capture("denied")
        for state in ("archived", "viewer"):
            if state == "viewer":
                records["capabilities"].update(role="viewer", edit=False, manage=False, review=False, operations=[])
            page.goto(index + "/" + SOURCE + "/2")
            expect(text).to_have_text(body)
            expect(edit).to_have_count(0)
            expect(page.get_by_role("button", name="Import file")).to_have_count(0)
            capture(state)
        assert not unexpected, unexpected
        assert posts == [root + x for x in ("context-preview", "knowledge/citations/verify",
                                              "knowledge/citations/verify", key + "/revisions")]
        return dict(width=width, height=height, theme=theme, intercepted=posts, forwarded_writes=0)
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
        (args.output / "knowledge.json").write_text(json.dumps(cases, indent=2))
        print(f"UX-19 synthetic knowledge journeys passed: {len(cases)}")
