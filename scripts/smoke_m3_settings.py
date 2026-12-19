"""UX-21 settings deep links and recovery in a production build, synthetic API only."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import expect, sync_playwright
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install, preview_origin


def check(browser, base, out, width, height, theme):
    page = browser.new_page(viewport=dict(width=width, height=height), color_scheme=theme, service_workers='block')
    page.set_default_timeout(6000)
    records = recovery_records()
    records['capabilities'].update(edit=True, manage=True, review=True, operations=[])
    records.update({
        'operations': dict(active=dict(queued=3, dispatching=2, unknown=1), recent=dict(completed=5),
                           oldest_queued_at=None, observed_at='2026-03-16T08:30:00Z',
                           failures=[dict(reason='WORKER_' + 'unavailable-' * 15 + '\u062f\u0647', count=2)]),
        'version-control/branches': dict(items=[], partial=False, initialized=False),
        'version-control/changes': dict(items=[], next_before=None),
        'mcp-servers': [],
        'model-runs/unknown': dict(items=[dict(run_id='unresolved-request', run_version=4, model_calls=[],
                                               created_at='2026-03-16T08:00:00Z', currency='USD',
                                               reservation_state='reserved', reserved_microusd=420000)],
                                   next_cursor=None),
    })
    records['setup'].update(workers=[dict(kind='planner', observation='stale', model_configuration='missing',
                                          seen_at=1710000000)])
    errors = install(page, WORKSPACE, records=records, workspace_name='Studio',
                     http_errors={'action-readiness': 503, 'interop/studio': 503})
    page.on('pageerror', lambda e: errors.append(str(e)))
    mode = 'admin'
    privileged = []

    def intercept(route):
        req = route.request
        url = urlparse(req.url)
        path = url.path.split('/' + WORKSPACE + '/')[-1]
        if req.method != 'GET':
            errors.append(req.method + ' ' + path)
            return route.abort()
        if path == '/api/workspaces':
            return route.fulfill(json=[dict(id=WORKSPACE, name='Studio', blueprint_id='fixture-company', version=2,
                                            description='', created_at='2026-01-01T10:00:00Z',
                                            archived_at='2026-02-01T10:00:00Z' if mode == 'archived' else None)])
        if path.startswith(('model-connections', 'model-runs', 'operations', 'mcp-servers', 'members', 'setup')):
            privileged.append((mode, path))
        if mode == 'denied' and path in ('operations', 'setup', 'model-connections/budget-policy/current'):
            return route.fulfill(status=403, json={'detail': 'Unavailable'})
        if path == 'model-connections/budget-policy/current':
            credits = 'currency=codex_credit' in url.query
            return route.fulfill(json=dict(configured=True, currency='codex_credit' if credits else 'USD',
                                           version=8 if credits else 3, limit_microusd=None if credits else 1500000,
                                           limit_microcredits=2700000 if credits else None))
        route.fallback()

    page.route('**/api/**', intercept)
    target = f'{base}/workspaces/{WORKSPACE}/settings'
    case = f'{width}-{theme}'

    def capture(label):
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (case, label)
        page.screenshot(path=out / f'{case}-{label}.png', animations='disabled')

    page.goto(target + '#operations')
    ops = page.locator('#operations')
    expect(ops.locator('summary').first).to_be_focused()
    expect(ops).to_contain_text('1 stale worker observation')
    ops.get_by_text('Recorded setup and worker observations').press('Enter')
    expect(ops.get_by_text('heartbeat stale', exact=False).first).to_be_visible()
    ops.locator('summary').first.scroll_into_view_if_needed()
    capture('operations')
    ops.get_by_role('link', name='Review unresolved model requests').press('Enter')
    unknown = page.locator('#unknown-model-runs')
    expect(unknown).to_be_focused()
    expect(unknown).to_contain_text('$0.42 declared maximum')
    expect(unknown.get_by_role('button', name='Close reservation')).to_be_disabled()
    capture('unknown')
    budget = page.get_by_role('region', name='Model budget')
    expect(budget).to_contain_text('USD · Budget revision 3')
    budget.get_by_label('Budget currency').select_option('codex_credit')
    expect(budget).to_contain_text('Codex credits · Budget revision 8')
    expect(budget).to_contain_text('Limit 2.7 Codex credits')
    expect(unknown).to_contain_text('$0.42 declared maximum')
    page.get_by_role('link', name='Repositories', exact=True).press('Enter')
    expect(page.locator('#repository-setup > summary')).to_be_focused()
    page.get_by_role('link', name='Tools and connections').press('Enter')
    expect(page.locator('#tool-connections summary').first).to_be_focused()
    expect(page.locator('#tool-connections')).to_contain_text('current native grant')
    page.get_by_role('button', name='Back to settings areas').press('Enter')
    expect(page.get_by_role('navigation', name='Settings areas')).to_be_focused()
    page.goto(target + '#model-budget')
    expect(page.locator('#model-budget')).to_have_attribute('open', '')
    expect(page.locator('#model-budget')).to_be_focused()
    mode = 'denied'
    page.get_by_role('link', name='Operations and recovery', exact=True).press('Enter')
    expect(ops.locator('summary').first).to_be_focused()
    ops.get_by_role('button', name='Refresh operations').click()
    ops.get_by_role('button', name='Refresh setup').click()
    expect(ops.get_by_text('Setup could not be refreshed', exact=False)).to_be_visible()
    expect(ops.get_by_text('heartbeat stale', exact=False)).to_have_count(0)
    expect(ops).to_contain_text('Operations could not be loaded')
    expect(ops.get_by_text('Queued', exact=True)).to_have_count(0)
    ops.get_by_text('Operations could not be loaded', exact=False).scroll_into_view_if_needed()
    capture('denied')
    for mode in ('archived', 'viewer'):
        if mode == 'viewer':
            records['capabilities'].update(edit=False, role='viewer', review=False, manage=False)
        page.goto(target + '#model-budget')
        page.reload(wait_until='networkidle')
        expect(page.get_by_role('navigation', name='Settings areas')).to_be_visible()
        expect(page.locator('#model-settings,#identity-operations,#operations,#tool-connections')).to_have_count(0)
        expect(page.locator('#workspace-lifecycle')).to_have_count(int(mode == 'archived'))
        assert not [p for state, p in privileged if state == mode], privileged
        capture(mode)
    page.close()
    print(case, 'passed', flush=True)
    return dict(width=width, height=height, theme=theme, status='PASS', writes=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--chrome')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    preview_origin(args.base_url)
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome)
        results = [check(browser, args.base_url.rstrip('/'), args.output, w, h, theme)
                   for w, h in [(320, 740), (390, 844), (1366, 768)] for theme in ['light', 'dark']]
        browser.close()
        (args.output / 'settings.json').write_text(json.dumps(results, indent=2) + '\n')
