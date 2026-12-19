"""Rehearse UX-13 successful writes against a disposable SQLite API with a built React app."""
from functools import partial
from pathlib import Path
from http.server import ThreadingHTTPServer
import os
import sys
import tempfile
from threading import Thread
from urllib.parse import urlparse
from unittest.mock import patch
from cryptography.fernet import Fernet
from playwright.sync_api import sync_playwright, expect
from smoke_workspace_journeys_browser import LocalAPI, isolated_environment, loopback_sockets
from smoke_task_document_browser import Preview

def exercise(api, origin, browser, output):
    ws = api.request('POST', '/api/workspaces', dict(name='Delivery workshop', description='', blueprint_id='blank'))
    root = '/workspaces/' + ws['id'] + '/'
    context = browser.new_context(viewport={'width': 390, 'height': 844}, color_scheme='light', service_workers='block')
    page = context.new_page()
    page.set_default_timeout(9000)
    errors, writes = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def route(r):
        req = r.request
        parts = urlparse(req.url)
        if not req.url.startswith(origin + '/'):
            errors.append('outside preview')
            return r.abort()
        if not parts.path.startswith('/api/'):
            return r.continue_()
        if req.method != 'GET':
            if req.method != 'POST' or parts.path != '/api' + root + kind:
                errors.append('unplanned write')
                return r.abort()
            writes.append(kind)
        response = api.client.request(req.method, parts.path + ('?' + parts.query if parts.query else ''),
                                      content=req.post_data_buffer, headers={'content-type': 'application/json'})
        r.fulfill(status=response.status_code, content_type='application/json', body=response.content)

    page.route('**/*', route)
    for kind, path in [('projects','projects'), ('goals','goals'), ('missions','missions/new'), ('manual-tasks','tasks/new')]:
        page.goto(origin + root + path)
        if kind in ('projects','goals'):
            page.locator('#new-' + kind[:-1]).click()
        form = page.locator('form.creation-form')
        form.locator('input, textarea').first.fill('Confirm the deployment notes')
        if kind == 'goals':
            for name, value in [('Metric name','Approval rate'), ('Unit','percent'), ('Baseline','2'), ('Target','3.5'), ('Time horizon','2028-01-01')]:
                form.get_by_label(name).fill(value)
        if kind == 'manual-tasks':
            form.get_by_label('Expected result').fill('Review the signed report.')
        with page.expect_response(lambda r: r.request.method == 'POST') as saved:
            form.locator('button[type=submit]').click()
        assert saved.value.status in (200, 201), saved.value.text()
        key = saved.value.json()['id']
        expect(page).to_have_url(origin + root + path.split('/')[0] + '/' + key)
        page.wait_for_load_state('networkidle')
        page.screenshot(path=output / (kind + '.png'))
        assert writes.count(kind) == 1 and not errors, errors
        print(kind, key, saved.value.status, page.url.split(origin)[-1], flush=True)
    context.close()

if __name__ == '__main__':
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'provider.key').write_bytes(Fernet.generate_key())
        (root / 'provider.key').chmod(0o600)
        with patch.dict(os.environ, isolated_environment(root), clear=True), loopback_sockets(bad):
            api = LocalAPI(root)
            try:
                api.start()
                with ThreadingHTTPServer(('127.0.0.1', 0), partial(Preview, directory='apps/web/dist')) as server:
                    Thread(target=server.serve_forever, daemon=True).start()
                    with sync_playwright() as pw:
                        browser = pw.chromium.launch(executable_path=sys.argv[2])
                        exercise(api, 'http://127.0.0.1:' + str(server.server_port), browser, output)
                        browser.close()
                    server.shutdown()
            finally:
                api.stop()
            assert not bad
