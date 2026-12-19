"""UX-13 intercepted creation requests, normal routes and recovery on the production bundle."""
import argparse
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install, preview_origin

TITLE = 'Verify ' + chr(0x0627) * 55 + ' delivery'
ROUTES = {'projects': 'projects', 'goals': 'goals', 'missions': 'missions/new', 'manual-tasks': 'tasks/new'}


def check(browser, args, width, theme, kind):
    context = browser.new_context(viewport={'width': width, 'height': 768 if width == 1366 else 900},
                                  color_scheme=theme, service_workers='block')
    page = context.new_page()
    page.set_default_timeout(4000)
    records = recovery_records()
    records['routines'] = {'items': [], 'next_before': None}
    records['capabilities']['operations'] = [{'method': 'POST', 'route': '/api/workspaces/{workspace_id}/' + kind}]
    unexpected = install(page, WORKSPACE, records=records, http_errors={'action-readiness': 503}, workspace_name='Sample studio')
    page.on('pageerror', lambda e: unexpected.append(str(e)))
    attempts = []
    pending = []

    def intercept(route):
        if route.request.method != 'POST':
            return route.fallback()
        assert urlparse(route.request.url).path == f'/api/workspaces/{WORKSPACE}/{kind}'
        attempts.append(route.request.post_data_json)
        pending.append(route)

    page.route('**/api/**', intercept)
    path = f'/workspaces/{WORKSPACE}/{ROUTES[kind]}'
    page.goto(args.base_url + path)
    trigger = page.locator('#new-' + kind[:-1])
    if kind in ('projects', 'goals'):
        trigger.click()
    form = page.locator('form.creation-form')
    submit = form.locator('button[type=submit]')
    first = form.locator('input, textarea').first
    submit.click()
    expect(first).to_be_focused()
    assert not attempts
    first.fill(TITLE)
    if kind == 'goals':
        for name, value in [('Metric name', 'Accuracy'), ('Unit', 'percent'), ('Baseline', '1.50'),
                            ('Target', '2.75'), ('Time horizon', '2028-01-01')]:
            form.get_by_label(name).fill(value)
    if kind == 'manual-tasks':
        form.get_by_label('Expected result').fill('Review the signed report.')
    if kind in ('projects', 'goals'):
        form.locator('summary').click()
        form.locator('textarea').fill('Optional notes')
    prefix = args.output / f'{kind}-{width}-{theme}'
    form.screenshot(path=str(prefix) + '-filled.png')
    with page.expect_request(lambda r: r.method == 'POST'):
        submit.click()
    expect(submit).to_be_disabled()
    form.evaluate('el => el.requestSubmit()')
    expect(first).to_be_disabled()
    assert len(attempts) == 1
    data = attempts[0]
    assert data.get({'projects': 'name', 'missions': 'objective'}.get(kind, 'title')) == TITLE
    if kind == 'goals':
        assert data['baseline_value'] == '1.50' and data['target_value'] == '2.75'
    if kind == 'manual-tasks':
        assert not any(key in data for key in ('goal_id', 'mission_id', 'repository_id'))
    if theme == 'dark':
        pending.pop().abort()
        expect(page.get_by_text('Connection lost.', exact=False).first).to_be_visible()
    else:
        pending.pop().fulfill(status=409, json={'detail': 'Check saved work'})
        expect(page.get_by_text('Check saved work', exact=False).first).to_be_visible()
    expect(first).to_have_value(TITLE)
    if kind != 'missions':
        expect(submit).to_have_text('Retry same request')
        with page.expect_request(lambda r: r.method == 'POST'):
            submit.click()
        assert attempts == [data, data]
        pending.pop().fulfill(status=503, json={'detail': 'Check saved work'})
        expect(submit).to_be_enabled()
    else:
        expect(submit).to_be_disabled()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    page.screenshot(path=str(prefix) + '-failure.png', full_page=True)
    page.on('dialog', lambda d: d.accept())
    form.get_by_role('button', name='Check missions' if kind == 'missions' else 'Cancel', exact=True).click()
    expect(form).not_to_be_visible()
    if kind in ('projects', 'goals'):
        expect(trigger).to_be_focused()
    assert not unexpected, unexpected
    context.close()
    print(kind, width, theme, 'PASS', flush=True)


def restricted(browser, args, archived):
    context = browser.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
    page = context.new_page()
    page.set_default_timeout(5000)
    records = recovery_records()
    records['routines'] = {'items': [], 'next_before': None}
    if not archived:
        records['capabilities'].update(role='viewer', edit=False, review=False)
    unexpected = install(page, WORKSPACE, records=records, workspace_name='Sample studio')
    if archived:
        page.route('**/api/workspaces', lambda route: route.fulfill(json=[{
            'id': WORKSPACE, 'name': 'Sample studio', 'blueprint_id': 'fixture-company',
            'created_at': '2026-01-01T00:00:00Z', 'archived_at': '2026-01-02T00:00:00Z'}]))
    for kind, path in ROUTES.items():
        page.goto(f'{args.base_url}/workspaces/{WORKSPACE}/{path}')
        if kind in ('projects', 'goals'):
            expect(page.locator('.' + kind + '-panel')).to_be_visible()
            expect(page.locator('#new-' + kind[:-1])).to_have_count(0)
        else:
            expect(page.get_by_text('creation is unavailable' if archived else 'requires editor access',
                                    exact=False).first).to_be_visible()
        expect(page.locator('form.creation-form')).to_have_count(0)
    assert not unexpected, unexpected
    context.close()
    print('archived' if archived else 'viewer', 'PASS', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', default='http://127.0.0.1:5173')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--chrome')
    args = parser.parse_args()
    preview_origin(args.base_url)
    args.output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome)
        restricted(browser, args, True)
        restricted(browser, args, False)
        for width in (320, 390, 1366):
            for theme in ('light', 'dark'):
                for kind in ROUTES:
                    check(browser, args, width, theme, kind)
        browser.close()
