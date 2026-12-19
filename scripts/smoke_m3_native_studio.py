"""Production Agent Studio with a disposable Local API and worker. No live model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
from urllib.parse import urlparse

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from acceptance_spa import serve
from smoke_workspace_journeys_browser import (
    MODEL_ID, PROVIDER_URL, SYNTHETIC_CREDENTIAL, configure_native_agent,
    isolated_environment, loopback_sockets,
)


class Fixture:
    def __init__(self, client):
        self.client = client
        self.calls = 0

    def request(self, method, path, body=None):
        response = self.client.request(method, path, json=body)
        response.raise_for_status()
        return response.json()

    def send(self, base_url, api_key, payload, *, timeout_seconds):
        assert base_url == PROVIDER_URL and api_key == SYNTHETIC_CREDENTIAL
        assert payload['model'] == MODEL_ID and not payload.get('tools')
        assert not self.calls and timeout_seconds == 30
        assert any('synthetic configuration test' in str(m['content']) for m in payload['messages'])
        self.calls += 1
        return {'model': MODEL_ID, 'choices': [{'finish_reason': 'stop', 'message': {
            'role': 'assistant', 'content': 'Fixture response from the bounded native worker.'}}],
            'usage': {'prompt_tokens': 16, 'completion_tokens': 10, 'total_tokens': 26}}


def check(browser, client, origin, database, out, width, height, theme):
    from agentic_company.chat_model_worker import ChatModelWorker
    from agentic_company.conversation_context import ConversationAuthoritySettings

    fixture = Fixture(client)
    wid = fixture.request('POST', '/api/workspaces', {
        'name': f'Studio {width} {theme}', 'blueprint_id': 'blank'})['id']
    base = f'/api/workspaces/{wid}'
    aid = configure_native_agent(fixture, wid)
    context = browser.new_context(viewport=dict(width=width, height=height),
                                  color_scheme=theme, service_workers='block')
    errors, writes = [], []

    def guard(route):
        req = route.request
        if not req.url.startswith(origin + '/'):
            errors.append('external request')
            return route.abort()
        if req.method != 'GET':
            if req.method != 'POST' or not req.url.startswith(origin + base + '/conversations'):
                errors.append('unexpected write')
                return route.abort()
            writes.append(urlparse(req.url).path)
        route.continue_()

    context.route('**/*', guard)
    context.route_web_socket('**/*', lambda ws: (errors.append('websocket'), ws.close()))
    page = context.new_page()
    page.set_default_timeout(12000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(f'{origin}/workspaces/{wid}/team')
    profile = f'/workspaces/{wid}/team/agents/{aid}'
    page.locator(f'.organization-agent-card a[href="{profile}/configuration"]').press('Enter')
    expect(page).to_have_url(origin + profile + '/configuration')
    page.get_by_role('button', name='Prepare test quote').press('Enter')
    confirm = page.get_by_role('button', name='Confirm cost and queue one test')
    expect(confirm).to_be_enabled()
    expect(page.locator('[aria-label="Synthetic Agent test"]')).to_contain_text(MODEL_ID)
    assert not fixture.calls and len(writes) == 3, writes
    conversation = writes[1].removesuffix('/messages')
    record = fixture.request('GET', conversation)
    assert record['agent_id'] == aid and record['visibility'] == 'private' and not record.get('project_id')
    turn = fixture.request('GET', conversation + '/turns')['items'][0]
    assert turn['run_id'] is None
    target = conversation + '/turns/' + turn['id']
    with page.expect_response(lambda r: r.url == origin + target + '/start') as start:
        confirm.press('Enter')
    assert start.value.ok, start.value.text()
    worker = ChatModelWorker(database, ConversationAuthoritySettings('local'), send=fixture.send)
    try:
        assert worker.run_once() and fixture.calls == 1
        assert not worker.run_once() and fixture.calls == 1
    finally:
        worker.engine.dispose()
    page.get_by_role('button', name='Inspect recorded result').press('Enter')
    evidence = page.locator('[aria-label="Recorded test evidence"]')
    expect(evidence).to_contain_text('Fixture response from the bounded native worker.')
    page.get_by_role('button', name='Refresh recorded result').click()
    expect(evidence).to_contain_text('Fixture response from the bounded native worker.')
    run = fixture.request('GET', target + '/run')
    assert run['test_model_id'] == MODEL_ID
    expect(evidence).to_contain_text('Recorded model: ' + MODEL_ID)
    expect(evidence).to_contain_text('Recorded cost:')
    assert run['state'] == 'completed' and not run['tool_calls']
    assert run['reservation']['state'] == 'settled', run['reservation']['state']
    assert writes == [base + '/conversations', conversation + '/messages', conversation + '/turns', target + '/start']
    assert not errors, errors
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    evidence.scroll_into_view_if_needed()
    image = out / f'{width}-{theme}.png'
    page.screenshot(path=image)
    unbound = fixture.request('POST', base + '/organization/agents',
                              {'name': 'Unconfigured', 'role': 'Unconfigured'})['id']
    page.goto(f'{origin}/workspaces/{wid}/team/agents/{unbound}/configuration')
    page.get_by_role('button', name='Prepare test quote').press('Enter')
    expect(page.get_by_text('Test blocked:', exact=False)).to_be_visible()
    expect(confirm).to_have_count(0)
    assert not errors and len(writes) == 7 and fixture.calls == 1, (errors, writes)
    context.close()
    return dict(workspace=wid, agent=aid, width=width, height=height, theme=theme, status='PASS', provider='deterministic',
                live_calls=0, fixture_calls=fixture.calls, tool_calls=0, reservation=run['reservation']['state'],
                screenshot_sha256=hashlib.sha256(image.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chrome')
    parser.add_argument('--dist', type=Path, default=Path('apps/web/dist'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    violations = []
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        key = root / 'provider.key'
        key.write_bytes(Fernet.generate_key())
        key.chmod(0o600)
        with patch.dict(os.environ, isolated_environment(root), clear=True), loopback_sockets(violations):
            from agentic_company.main import create_app
            database = os.environ['DATABASE_URL']
            app = create_app(database)
            with TestClient(app) as client, serve(app, args.dist.resolve()) as origin, sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=args.chrome)
                cases = [check(browser, client, origin, database, args.output, w, h, theme)
                         for w, h in [(320, 740), (390, 844), (1366, 768)] for theme in ('light', 'dark')]
                browser.close()
    assert not violations, violations
    (args.output / 'report.json').write_text(json.dumps(cases, indent=2) + '\n')
    print('Native Studio scenarios passed', len(cases))


if __name__ == '__main__':
    main()
