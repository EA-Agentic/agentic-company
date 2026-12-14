"""Drive a real SDK against the native server in an isolated installation."""
import json
import os
from pathlib import Path
import subprocess
import time

import httpx
from uuid import uuid4

from acceptance_spa import serve
from agentic_company.m6_virtual_mcp import ENV as VIRTUAL_SERVER_CONFIG
from agentic_company.service_identity import ADMIN, SERVICE_MCP, SERVICE_SCOPE, SERVICE_VIRTUAL_MCP
from test_security import login, secured_client, signing_key  # noqa: F401


def test_native_mcp_catalog_and_exact_reads(tmp_path, monkeypatch, signing_key):
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    audience = "fixture-service-audience"
    with secured_client(f"sqlite:///{tmp_path}/mcp.db", signing_key, bootstrap=True,
                        service_audience=audience) as (client, app, token, state):
        flow = login(client, state)
        callback = client.get("/api/auth/callback", params={"state": flow, "code": "trusted-code"})
        assert callback.status_code == 302
        headers = {"X-CSRF-Token": client.get("/api/auth/session").json()["csrf_token"],
                   "Origin": app.state.security.settings.public_url}
        ws = client.post("/api/workspaces", headers=headers, json={"name": "SDK fixture", "blueprint_id": "blank"})
        assert ws.status_code == 201, ws.text
        wid = ws.json()["id"]
        grant = client.post(ADMIN.format(workspace_id=wid), headers=headers, json={
            "request_id": str(uuid4()), "client_id": "sdk-client", "subject": "sdk-reader",
            "operation": "workspace.metadata.read", "purpose": "Verify read-only integration",
            "expires_in_seconds": 300})
        assert grant.status_code == 201, grant.text
        path = SERVICE_MCP.format(workspace_id=wid, grant_id=grant.json()["id"])
        virtual = SERVICE_VIRTUAL_MCP.format(workspace_id=wid, server_name="inventory")
        monkeypatch.setenv(VIRTUAL_SERVER_CONFIG, json.dumps([{"workspace_id": wid, "name": "inventory",
                           "bindings": [{"alias": "warehouse", "grant_id": grant.json()["id"]}]}]))
        bearer = token("sdk-reader", audience=audience, agentic_principal_type="service",
                       azp="sdk-client", scope=SERVICE_SCOPE, exp=int(time.time()) + 240)
        (tmp_path / "assets").mkdir()
        with serve(app, tmp_path) as origin:
            for endpoint in (path, virtual):
                result = subprocess.run([os.environ["MCP_SDK_PYTHON"], str(Path(__file__).with_name("client.py"))],
                                        text=True, capture_output=True, timeout=60,
                                        input=json.dumps({"token": bearer, "workspace": wid, "url": origin + endpoint}))
                assert result.returncode == 0, result.stderr.replace(bearer, "[redacted]")
            revoked = client.post(ADMIN.format(workspace_id=wid) + "/" + grant.json()["id"] + "/revoke",
                                  json={"expected_version": 1}, headers=headers)
            assert revoked.is_success, revoked.text
            for endpoint in (path, virtual):
                response = httpx.get(origin + endpoint, headers={"Authorization": "Bearer " + bearer})
                assert response.status_code in (403, 404), response.text
