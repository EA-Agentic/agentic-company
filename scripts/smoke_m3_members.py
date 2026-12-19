"""ORG-05. Built SPA with intercepted transport to FastAPI and synthetic signed OIDC sessions."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright
from test_security import grant, signing_key  # noqa: F401
from test_workspace_invitations import browser_member, oidc_workspace  # noqa: F401


@pytest.mark.parametrize('width,height', [(320, 740), (390, 844), (1366, 768)])
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_workspace_people(oidc_workspace, tmp_path, width, height, theme):
    c = oidc_workspace
    origin = c.app.state.security.settings.public_url
    dist = Path(os.getenv('ORG05_DIST', 'apps/web/dist')).resolve()
    assert (dist / 'index.html').is_file()
    out = Path(os.getenv('ORG05_OUTPUT', tmp_path))
    out.mkdir(exist_ok=True, parents=True)
    actor = 'people-admin'
    target = 'reviewer-' + 'long-' * 11 + '\u062f\u0647'
    grant(c.admin, c.token, c.wid, actor, 'admin')
    grant(c.admin, c.token, c.wid, target, 'editor')
    writes = []
    errors = []
    conflict = True
    inbox = c.url + '/invitations'
    settings = f'{origin}/workspaces/{c.wid}/settings'

    with browser_member(c, actor) as account, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('CHROME_EXECUTABLE'))
        page = browser.new_page(viewport=dict(width=width, height=height), color_scheme=theme, service_workers='block')
        page.on('pageerror', lambda e: errors.append(type(e).__name__))
        page.set_default_timeout(10000)
        page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{
            async writeText(value){window.copiedOnce = value===document.querySelector('.workspace-invitation-link input').value}
        }})""")

        def serve(route):
            nonlocal conflict
            req = route.request
            url = urlsplit(req.url)
            if not req.url.startswith(origin + '/'):
                errors.append('outside fixture')
                return route.abort()
            if url.path.startswith('/api/'):
                if req.method != 'GET':
                    writes.append((req.method, url.path))
                    if req.method == 'PUT' and url.path == c.url + '/members' and conflict:
                        conflict = False
                        return route.fulfill(status=409, json={'detail': 'Simulated change'})
                headers = {k: v for k, v in req.headers.items() if k in ('x-csrf-token', 'origin', 'content-type')}
                response = account.request(req.method, req.url, headers=headers, content=req.post_data_buffer)
                return route.fulfill(status=response.status_code, body=response.content,
                                     content_type=response.headers.get('content-type', 'application/json'))
            resource = (dist / url.path.lstrip('/')).resolve()
            if not resource.is_relative_to(dist):
                return route.abort()
            route.fulfill(path=resource if resource.is_file() else dist / 'index.html')

        page.route('**/*', serve)
        page.goto(settings)
        page.get_by_role('link', name='Members and access').press('Enter')
        members = page.get_by_role('region', name='Workspace members')
        invites = page.get_by_role('region', name='Invite a person')
        row = members.get_by_role('listitem').filter(has_text=target)
        row.get_by_role('button', name='Edit access').press('Enter')
        expect(members.get_by_label('Identity provider subject')).to_be_focused()
        members.get_by_label('Role', exact=True).select_option('viewer')
        save = members.get_by_role('button', name='Save access')
        save.press('Enter')
        expect(members.get_by_role('alert')).to_contain_text('Member access changed')
        expect(save).to_be_disabled()
        page.locator('.workspace-admin-toolbar button').press('Enter')
        expect(row).to_contain_text('Editor')
        save.press('Enter')
        expect(row).to_contain_text('Viewer')
        expect(members.get_by_role('status')).to_contain_text('Current role is Viewer')
        assert next(m['role'] for m in account.get(c.url + '/members').json() if m['subject'] == target) == 'viewer'
        subject = invites.get_by_label('Identity provider subject')
        subject.fill('invited-person')
        invites.get_by_role('combobox', name='Role', exact=True).select_option('reviewer')
        invites.get_by_role('combobox', name='Expires after').select_option('3600')
        create = invites.get_by_role('button', name='Create invitation')
        create.press('Enter')
        field = invites.get_by_label('One-time share link')
        expect(field).to_be_focused()
        link = field.input_value()
        assert link.startswith(origin + '/#workspace-invite=')
        history = account.get(inbox).json()['items']
        assert len(history) == 1 and history[0]['role'] == 'reviewer'
        assert history[0]['expires_at'] - history[0]['created_at'] == 3600
        assert 'invite_link' not in history[0]
        expect(invites.get_by_role('listitem')).to_contain_text('Reviewer · pending')
        invites.get_by_role('button', name='Copy link').press('Enter')
        page.wait_for_function('window.copiedOnce === true')
        invites.get_by_role('button', name='Hide link').press('Enter')
        expect(field).to_have_count(0)
        assert page.evaluate("""!JSON.stringify([localStorage,sessionStorage,history.state,document.body.innerText,location.href])
                              .includes('workspace-invite=')""")
        invites.get_by_role('button', name='Revoke', exact=True).press('Enter')
        invites.get_by_role('button', name='Confirm revoke').press('Enter')
        expect(invites.get_by_role('listitem')).to_contain_text('Reviewer · revoked')
        assert account.get(inbox).json()['items'][0]['state'] == 'revoked'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        invites.get_by_role('listitem').scroll_into_view_if_needed()
        page.screenshot(path=out / f'people-{width}-{theme}.png')
        subject.fill('draft-person')
        grant(c.admin, c.token, c.wid, actor, 'viewer')
        create.press('Enter')
        expect(invites).to_have_count(0)
        expect(members).to_have_count(0)
        expect(page.get_by_text('invited-person')).to_have_count(0)
        assert account.get(inbox).status_code in (403, 404)
        assert writes == [('PUT', c.url + '/members')] * 2 + [
            ('POST', inbox), ('POST', inbox + '/' + history[0]['id'] + '/revoke'), ('POST', inbox)]
        assert not errors, errors
        (out / f'people-{width}-{theme}.json').write_text(json.dumps({
            'id': f'test_workspace_people[{theme}-{width}-{height}]',
            'entry': f'/workspaces/{c.wid}/settings',
            'route': f'/workspaces/{c.wid}/settings#workspace-members',
            'viewport': [width, height], 'theme': theme,
            'role': 'admin', 'mode': 'intercepted', 'image': f'people-{width}-{theme}.png',
            'api': 'FastAPI TestClient with ephemeral SQLite and signed synthetic OIDC',
            'injected': 'One role update conflict', 'writes': len(writes),
        }, indent=2) + '\n')
        browser.close()
