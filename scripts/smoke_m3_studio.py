"""Direct Agent configuration links with synthetic access states and no provider calls."""
import argparse
from playwright.sync_api import expect, sync_playwright
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install, preview_origin


def check(browser, base, mode, width, height, theme):
    page = browser.new_page(viewport=dict(width=width, height=height), color_scheme=theme, service_workers='block')
    records = recovery_records()
    agent = records['organization/agents'][0]
    agent.update(enabled=mode != 'disabled', name='Research-' * 16 + '\u062f\u0647')
    aid = agent['id']
    manage = mode != 'viewer'
    records['capabilities'].update(edit=manage, review=manage, manage=manage, operations=[])
    if mode in ('active', 'disabled'):
        records['tool-catalog'] = {'items': []}
        records[f'organization/agents/{aid}/tool-grants'] = {'items': []}
        records[f'organization/agents/{aid}/knowledge-policy'] = {'policy': None, 'version': 1}
    else:
        records.pop(f'model-connections/agent-bindings/{aid}', None)
    errors = install(page, WORKSPACE, records=records, workspace_name='Studio', http_errors={'action-readiness': 503})
    page.on('pageerror', lambda e: errors.append(str(e)))
    if mode == 'archived':
        page.route('**/api/workspaces', lambda r: r.fulfill(json=[dict(id=WORKSPACE,
                   name='Studio', blueprint_id='fixture-company',
                   created_at='2026-01-01T10:00:00Z', archived_at='2026-01-02T10:00:00Z')]))
    page.goto(f'{base}/workspaces/{WORKSPACE}/team/agents/{aid}/configuration', wait_until='networkidle')
    nav = page.get_by_role('navigation', name='Agent Studio sections')
    for label, heading in zip(['Role', 'Model', 'Skills', 'Knowledge', 'Tools', 'Test'],
                              ['Role and capability', 'Model', 'Advisory skills', 'Knowledge', 'Tool access', 'Test session']):
        nav.get_by_role('button', name=label, exact=True).press('Enter')
        expect(page.get_by_role('heading', name=heading, exact=True)).to_be_focused()
    expect(page.get_by_role('button', name='Prepare test quote')).to_have_count(int(mode == 'active'))
    expect(page.get_by_role('link', name='Start a conversation')).to_have_count(int(mode == 'active'))
    if mode != 'active':
        expect(page.get_by_text('New assistant reply readiness')).to_have_count(0)
    if mode in ('viewer', 'archived'):
        expect(page.get_by_role('button', name='Change model')).to_have_count(0)
    assert not errors, errors
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (mode, width)
    page.close()
    print(mode, width, theme, 'passed', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--chrome')
    args = parser.parse_args()
    preview_origin(args.base_url)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome)
        for width, height in [(320, 740), (390, 844), (1366, 768)]:
            for theme in ['light', 'dark']:
                for mode in ['archived', 'viewer', 'disabled', 'active']:
                    check(browser, args.base_url, mode, width, height, theme)
        browser.close()
