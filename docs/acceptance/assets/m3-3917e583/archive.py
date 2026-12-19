"""Archived Team on a disposable intercepted SPA. Run with PYTHONPATH=scripts."""
from playwright.sync_api import sync_playwright, expect
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/tmp/chromium')
    for w, h in [(1366, 768), (390, 844), (320, 740)]:
        for t in ['light', 'dark']:
            page = browser.new_page(viewport=dict(width=w, height=h), color_scheme=t, service_workers='block')
            records = recovery_records()
            records['capabilities'].update(edit=True, manage=True, review=True)
            records['organization/agents'][0]['name'] = 'Engineer ' + 'review-' * 22 + '\u062f\u0647'
            records['organization/teams'] = []
            records['organization/templates'] = [dict(id='company', builtin=True, version=1,
                                                definition=dict(name='Delivery', roles=[]))]
            errors = install(page, WORKSPACE, records=records, workspace_name='Team workshop')
            page.route('**/api/workspaces', lambda r: r.fulfill(json=[dict(id=WORKSPACE,
                       name='Team workshop', blueprint_id='fixture-company',
                       created_at='2026-01-01T10:00:00Z', archived_at='2026-01-02T10:00:00Z')]))
            page.goto(f'http://127.0.0.1:5196/workspaces/{WORKSPACE}/team')
            card = page.locator('.organization-agent-card').first
            expect(card).to_contain_text('Engineer')
            expect(page.locator('.organization-agent-actions a')).to_have_count(0)
            expect(page.get_by_text('Preview template')).to_have_count(0)
            card.scroll_into_view_if_needed()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            print(w, t, 'passed')
            page.close()
    browser.close()
