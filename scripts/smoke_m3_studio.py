"""Direct Agent configuration links with synthetic access states and no provider calls."""
import argparse
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install, preview_origin


def check(browser, base, mode, width, height, theme, output):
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
        records[f'organization/agents/{aid}/knowledge-policy'] = {'policy': None, 'revision': 1}
    else:
        records.pop(f'model-connections/agent-bindings/{aid}', None)
    if mode == 'active':
        records['capabilities']['operations'] = [
            dict(method='PUT', route='/api/workspaces/{workspace_id}/organization/agents/{agent_id}/knowledge-policy')]
        records['model-connections'] = [dict(id='studio', name='Workspace provider', version=3,
                                             credential_saved=True, enabled=True)]
        records['model-connections/studio/models'] = dict(items=[
            dict(id='sample', name='Sample', model_id='preview', version=2, enabled=True,
                 connection_enabled=True, connection_version=3, connection_version_at_registration=3)],
                 next_cursor=None)
    errors = install(page, WORKSPACE, records=records, workspace_name='Studio', http_errors={'action-readiness': 503})
    page.on('pageerror', lambda e: errors.append(str(e)))
    if mode == 'archived':
        page.route('**/api/workspaces', lambda r: r.fulfill(json=[dict(id=WORKSPACE,
                   name='Studio', blueprint_id='fixture-company',
                   created_at='2026-01-01T10:00:00Z', archived_at='2026-01-02T10:00:00Z')]))
    team = f'{base}/workspaces/{WORKSPACE}/team'
    profile_url = f'{team}/agents/{aid}'
    if mode == 'active':
        page.goto(team, wait_until='networkidle')
        page.locator(f'.organization-agent-card a[href="{profile_url.removeprefix(base)}"]').click()
        expect(page).to_have_url(profile_url)
        page.get_by_role('button', name='Configuration', exact=True).click()
        expect(page).to_have_url(profile_url + '/configuration')
    else:
        page.goto(profile_url + '/configuration', wait_until='networkidle')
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
    if mode == 'active':
        attempts, prompts = [], []
        policy = f'organization/agents/{aid}/knowledge-policy'

        def conflict(route):
            if route.request.method != 'PUT':
                return route.fallback()
            attempts.append(route.request.post_data_json)
            records[policy] = {'policy': None, 'revision': 2}
            route.fulfill(status=409, json={'detail': 'Policy changed'})

        def keep_draft(dialog):
            prompts.append(dialog.message)
            dialog.dismiss()

        page.on('dialog', keep_draft)
        page.route(f'**/workspaces/{WORKSPACE}/{policy}', conflict)
        page.get_by_role('button', name='Change model').click()
        page.get_by_label('Provider connection').select_option('studio')
        profile = page.get_by_label('Model profile')
        profile.select_option('sample')
        expect(page.get_by_role('button', name='Prepare test quote')).to_have_count(0)
        page.get_by_role('button', name='Overview', exact=True).click()
        page.get_by_role('button', name='Return to draft').click()
        expect(profile).to_have_value('sample')
        page.locator('.ux-agent-detail a.workspace-back-link').last.click()
        expect(profile).to_have_value('sample')
        page.get_by_role('button', name='Refresh configuration', exact=True).click()
        expect(profile).to_have_value('sample')
        with page.expect_event('dialog'):
            page.evaluate('history.back()')
        expect(page).to_have_url(profile_url + '/configuration')
        expect(profile).to_have_value('sample')
        assert len(prompts) == 3, prompts
        page.get_by_role('button', name='Cancel', exact=True).click()
        expect(page.locator('.ux-studio-draft')).to_have_count(0)
        expect(page.get_by_role('button', name='Prepare test quote')).to_be_visible()
        source = records['knowledge/sources']['items'][0]['id']
        page.get_by_label('Add source', exact=False).first.select_option(source)
        save = page.get_by_role('button', name='Save Knowledge policy')
        save.click()
        compare = page.get_by_text('Compare saved policy v2')
        expect(compare).to_be_visible()
        compare.press('Enter')
        expect(save).to_be_disabled()
        expect(page.get_by_role('button', name='Remove', exact=True)).to_be_visible()
        page.get_by_role('button', name='Reload policy', exact=True).click()
        assert len(prompts) == 4 and attempts == [dict(source_ids=[source], suggest_references=False,
                                                     expected_revision=1)], (prompts, attempts)
        expect(page.get_by_text('Policy v1', exact=False)).to_contain_text('Unsaved changes')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (mode, width)
        if output:
            compare.scroll_into_view_if_needed()
            page.screenshot(path=output / f'{width}-{theme}-draft.png')
    assert not errors, errors
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (mode, width)
    page.close()
    print(mode, width, theme, 'passed', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--chrome')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    preview_origin(args.base_url)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome)
        for width, height in [(320, 740), (390, 844), (1366, 768)]:
            for theme in ['light', 'dark']:
                for mode in ['archived', 'viewer', 'disabled', 'active']:
                    check(browser, args.base_url, mode, width, height, theme, args.output)
        browser.close()
