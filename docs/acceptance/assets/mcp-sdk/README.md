# Native MCP service and virtual gateway verification

The official Python MCP client 1.26.0 negotiated protocol 2025-11-25
over loopback HTTP. It discovered one tool, resource and prompt and
read the exact native Workspace through both its service grant and a
virtual gateway alias. The tool and resource returned the same Workspace
status. Revoking the grant denied access to both endpoints with the same
unexpired token. A browser administrator created and revoked the real native
grant; the issuer and identity are synthetic. This does not exercise external
IdP registration, arbitrary downstream tools or a third-party deployment.

Use a separate interpreter for the client to preserve the application's
dependency lock. From a repository checkout with the API test dependencies:

```sh
python -m venv /tmp/ac-mcp-client
/tmp/ac-mcp-client/bin/pip install mcp==1.26.0
MCP_SDK_PYTHON=/tmp/ac-mcp-client/bin/python PYTHONPATH=apps/api:scripts:apps/api/tests \
  python -m pytest -q docs/acceptance/assets/mcp-sdk/test_client.py
```

Local SQLite integration: 1 passed in 14.47 seconds, zero skipped.
The first fixture run stopped at the explicit OIDC bootstrap guard.
The corrected isolated fixture selects explicit schema setup and leaves
that guard active. No model or remote workspace request was needed.
