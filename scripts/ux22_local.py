"""Run native workspace regressions against a disposable, loopback-only Local API."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from fastapi.testclient import TestClient

from acceptance_spa import serve
from demo_workspace import request, seed_example
from smoke_workspace_journeys_browser import isolated_environment, loopback_sockets

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chrome', default='/usr/bin/google-chrome')
    parser.add_argument('--report', default='.local/ux-audit/ux22/regression.json')
    args = parser.parse_args()
    violations = []
    with tempfile.TemporaryDirectory() as tmp:
        env = isolated_environment(tmp)
        env['PYTHONPATH'] = str(ROOT / 'apps/api')
        with patch.dict(os.environ, env, clear=True), loopback_sockets(violations):
            sys.path.insert(0, env['PYTHONPATH'])
            from agentic_company.main import create_app

            app = create_app(env['DATABASE_URL'])
            dist = ROOT / 'apps/web/dist'
            (dist / 'assets').mkdir(parents=True, exist_ok=True)
            with TestClient(app), serve(app, dist) as url:
                api = url + '/api'
                workspace, _, _ = seed_example(api)
                org = f'/workspaces/{workspace}/organization'
                if not request(api, org + '/agents'):
                    apply = org + '/templates/company/apply'
                    plan = request(api, apply, {'dry_run': True})
                    if plan['conflicts'] or len(plan['agents']) != 5:
                        raise RuntimeError('Unexpected synthetic team plan')
                    request(api, apply, {'expected_plan_sha256': plan['plan_sha256']})
                result = subprocess.run([
                    sys.executable, 'scripts/ux1_acceptance_suite.py', '--workspace-id', workspace,
                    '--base-url', url, '--server-mode', 'preview', '--with-build', '--with-performance',
                    '--capture-review', '--timeout', '420', '--chrome', args.chrome,
                    '--report', str(Path(args.report).resolve()),
                ], cwd=ROOT)
    if violations:
        raise RuntimeError('Non-loopback access attempted by the disposable API')
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
