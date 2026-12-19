"""Team setup on a production build with intercepted, synthetic API records."""
import argparse
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from smoke_workspace_recovery_browser import WORKSPACE, recovery_records, install, preview_origin


def check(page, base, out, case):
    records = recovery_records()
    records['capabilities'].update(edit=True, review=True, manage=True, operations=[
        dict(method='POST', route='/api/workspaces/{workspace_id}/organization/templates/{template_id}/apply')])
    seed = records['organization/agents'][0]
    profiles = [dict(seed, id=f'00000000-0000-4000-8000-{i+5101:012}', enabled=i != 14,
                     name=f'Engineer {i}', capabilities=['research' if i != 14 else 'planning-only'])
                for i in range(15)]
    records.update({'organization/templates': [dict(id='company', builtin=True, version=1,
                    definition=dict(name='Delivery', roles=[dict(title='Engineer')]))],
                    'organization/agents': [], 'organization/teams': [],
                    'organization/collaborations': [], 'organization/relations': []})
    errors = install(page, WORKSPACE, records=records, workspace_name='Team workshop')
    page.on('pageerror', lambda e: errors.append(str(e)))
    attempts = []
    previews = []

    def respond(route):
        assert route.request.method == 'POST'
        data = route.request.post_data_json
        if data == {'dry_run': True}:
            previews.append('invalid' if not previews else ('b' if attempts else 'a') * 64)
            route.fulfill(json=dict(template_id='company', version=1, team_name='Delivery',
                          agents=[dict(p, key=p['id'], title='Engineer') for p in profiles],
                          relations=[], plan_sha256=previews[-1], conflicts=[]))
            return
        assert data == {'expected_plan_sha256': previews[-1]}
        attempts.append(previews[-1])
        if len(attempts) == 1:
            route.fulfill(status=409, json={'detail': 'Plan changed'})
            return
        records['organization/agents'] = profiles
        records['organization/teams'] = [dict(id='delivery', name='Delivery',
                                         member_ids=[p['id'] for p in profiles])]
        route.fulfill(json={'team_id': 'delivery'})

    def capture(step):
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), case
        page.screenshot(path=out / f'{case}-{step}.png')

    page.route('**/organization/templates/company/apply', respond)
    page.set_default_timeout(6000)
    page.goto(f'{base}/workspaces/{WORKSPACE}/team')
    expect(page.get_by_text('Continue with manual Work')).to_be_visible()
    preview = page.get_by_role('button', name=re.compile('Preview template'))
    apply = page.get_by_role('button', name='Create reviewed team')
    preview.press('Enter')
    expect(page.get_by_text('This preview does not match', exact=False)).to_be_visible()
    expect(apply).to_have_count(0)
    preview.press('Enter')
    expect(page.locator('#organization-template-review')).to_be_focused()
    capture('preview')
    page.get_by_role('button', name='Close preview').press('Enter')
    expect(preview).to_be_focused()
    preview.click()
    apply.click()
    expect(page.get_by_text('Team change not confirmed', exact=False)).to_be_visible()
    expect(apply).to_have_count(0)
    page.get_by_role('button', name='Refresh activity').click()
    preview.click()
    apply.click()
    cards = page.locator('.organization-agent-card')
    expect(cards).to_have_count(12)
    page.get_by_role('button', name='Show more profiles').click()
    expect(cards).to_have_count(15)
    page.get_by_label('Search profiles by name, role or capability').fill('planning-only')
    expect(cards).to_have_count(1)
    expect(cards).to_contain_text('Engineer 14')
    cards.first.scroll_into_view_if_needed()
    capture('filtered')
    records['capabilities'].update(edit=False, review=False, manage=False, operations=[])
    page.reload()
    expect(cards).to_have_count(12)
    expect(preview).to_have_count(0)
    expect(cards.locator('.organization-agent-actions a')).to_have_count(0)
    assert attempts == ['a' * 64, 'b' * 64] and not errors, errors
    print(case, 'passed', flush=True)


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
        for width, height in [(1366, 768), (390, 844), (320, 740)]:
            for theme in ['light', 'dark']:
                context = browser.new_context(viewport=dict(width=width, height=height),
                                              color_scheme=theme, service_workers='block')
                check(context.new_page(), args.base_url, args.output, f'{width}-{theme}')
                context.close()
        browser.close()
