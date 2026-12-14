"""Managed read authority must survive both response-boundary checks."""

from threading import Event
from uuid import uuid4

import pytest
from fastapi.responses import StreamingResponse
from sqlalchemy.exc import OperationalError

from test_security import signing_key  # noqa: F401
from test_workspace_invitations import browser_member, oidc_workspace  # noqa: F401


@pytest.mark.parametrize("cutoff", ["before_headers", "between_chunks", "storage_unavailable"])
def test_managed_response_rechecks_live_authority(oidc_workspace, monkeypatch, cutoff):
    ctx = oidc_workspace
    policy_path = ctx.url + "/identity/managed-mapping"
    proposal = {
        "issuer": ctx.app.state.security.settings.issuer,
        "version": 1,
        "rules": [{"kind": "group", "value": "/Readers", "role": "viewer"}],
    }
    with browser_member(ctx, "admin") as admin:
        preview = admin.post(ctx.url + "/identity/mapping-preview", json=proposal).json()
        assert (
            admin.put(
                policy_path,
                json={**proposal, "enabled": True, "expected_proposal_sha256": preview["proposal_sha256"]},
            ).status_code
            == 200
        )
        ctx.identity["override"] = {"groups": ["/Readers"], "resource_access": {}}
        with browser_member(ctx, "stream-" + uuid4().hex) as member:
            assert member.get(ctx.url).status_code == 200
            pid = admin.get(policy_path + "/members").json()["items"][0]["principal_id"]
            route = next(
                r
                for r in ctx.app.routes
                if getattr(r, "path", None) == "/api/workspaces/{workspace_id}/capabilities"
            )
            security = ctx.app.state.security
            first_checked = Event()

            def revoke():
                response = admin.put(
                    policy_path + "/members/" + pid, json={"expected_version": 0, "blocked": True}
                )
                assert response.status_code == 200

            def body():
                yield b"first chunk\n"
                if cutoff != "between_chunks":
                    return
                assert first_checked.wait(10)
                revoke()
                yield b"second chunk\n"

            def fixture_response(**kwargs):
                if cutoff == "before_headers":
                    revoke()
                if cutoff == "storage_unavailable":

                    def unavailable(*args):
                        raise OperationalError(
                            "read authority", {}, RuntimeError("fixture storage unavailable")
                        )

                    monkeypatch.setattr(security, "role_source", unavailable)
                return StreamingResponse(body(), media_type="text/plain")

            checked = security.check_managed_read_delivery
            seen = []

            def observe(request):
                checked(request)
                seen.append(True)
                if len(seen) == 2:
                    first_checked.set()

            monkeypatch.setattr(route.dependant, "call", fixture_response)
            monkeypatch.setattr(security, "check_managed_read_delivery", observe)
            response = member.get(ctx.url + "/capabilities")
            if cutoff == "between_chunks":
                assert response.status_code == 200 and response.content == b"first chunk\n"
                assert len(seen) == 2
            else:
                assert response.status_code == (403 if cutoff == "before_headers" else 503)
                assert b"first chunk" not in response.content
