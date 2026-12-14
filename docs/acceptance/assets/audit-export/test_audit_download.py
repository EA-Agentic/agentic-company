"""Download consecutive scoped audit pages through Settings with a synthetic OIDC admin."""
import json
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from agentic_company.security_models import SecurityAuditRow
from test_security import grant, secured, signing_key, workspace  # noqa: F401


def test_download_two_scoped_pages(secured):
    client, app, token, _ = secured
    wid = workspace(client, token)
    grant(client, token, wid, "export-admin", "admin")
    with app.state.security.factory() as session:
        for index in range(502):
            session.add(SecurityAuditRow(request_id=str(uuid4()), workspace_id=wid,
                        action="access_denied", route="/api/workspaces/{workspace_id}/members",
                        method="GET", status_code=403, created_at=index))
        session.commit()
    with serve(app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
        with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
            page = browser.new_page(extra_http_headers={"Authorization": "Bearer " + token("export-admin")})
            page.goto(f"{url}/workspaces/{wid}/settings")
            page.wait_for_load_state("networkidle")
            page.get_by_text("Members, identity, audit and operations", exact=True).click()
            events = page.get_by_role("region", name="Security audit")
            events.get_by_label("Filter by action").select_option("access_denied")
            ids = set()
            for name, count in (("Export audit JSON", 500), ("Export older events", 2)):
                with page.expect_download() as downloaded:
                    events.get_by_role("button", name=name).click()
                result = json.loads(downloaded.value.path().read_bytes())
                batch = {row["id"] for row in result["items"]}
                assert len(batch) == count and ids.isdisjoint(batch)
                assert result["workspace_id"] == wid and result["action"] == "access_denied"
                ids.update(batch)
            expect(events.get_by_role("button", name="Export older events")).to_have_count(0)
            assert len(ids) == 502
