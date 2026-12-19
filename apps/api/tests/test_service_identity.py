"""Signed service metadata reads and in-process delegated authority."""
from dataclasses import replace
import os
import time
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from agentic_company import service_identity as identity
from agentic_company.security_models import SecurityAuditRow
from test_security import login, secured_client, signing_key  # noqa: F401

AUDIENCE = "fixture-service"
OPERATION = "workspace.metadata.read"
CLIENT = "inventory"
SUBJECT = "inventory-reader"


@pytest.fixture
def service(tmp_path, monkeypatch, signing_key):
    url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    if url:
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    with secured_client(url or f"sqlite:///{tmp_path}/service.db", signing_key, bootstrap=not url,
                        service_audience=AUDIENCE) as (client, app, token, state):
        flow = login(client, state)
        result = client.get("/api/auth/callback", params={"state": flow, "code": "trusted-code"})
        assert result.status_code == 302, result.text
        security = app.state.security
        admin = {"X-CSRF-Token": client.get("/api/auth/session").json()["csrf_token"],
                 "Origin": security.settings.public_url}
        ws = client.post("/api/workspaces", headers=admin, json={
            "name": "Delegation fixture", "blueprint_id": "blank"})
        assert ws.status_code == 201, ws.text
        wid = ws.json()["id"]
        path = identity.ADMIN.format(workspace_id=wid)
        request = {"request_id": str(uuid4()), "client_id": CLIENT, "subject": SUBJECT,
                   "operation": OPERATION, "purpose": "Inspect workspace status", "expires_in_seconds": 600}
        grant = client.post(path, headers=admin, json=request)
        assert grant.status_code == 201, grant.text
        assert client.post(path, headers=admin, json=request).json() == grant.json()
        gid = grant.json()["id"]
        now = int(time.time())
        who = identity.ServicePrincipal(grant.json()["service_principal_id"], security.settings.issuer,
                                        CLIENT, SUBJECT, AUDIENCE, now, now + 240)
        authority = identity.DatabaseCredentialAuthority(security.factory, security.settings)

        def signed(**changes):
            return token(SUBJECT, **{"audience": AUDIENCE, "azp": CLIENT, "scope": identity.SERVICE_SCOPE,
                        "agentic_principal_type": "service", "exp": int(time.time()) + 240, **changes})

        yield SimpleNamespace(api=client, admin=admin, security=security, factory=security.factory,
            authority=authority, wid=wid, path=path, gid=gid, request=request, signed=signed, who=who,
            endpoint=identity.SERVICE.format(workspace_id=wid, grant_id=gid) + "/workspace")


def test_service_authentication_and_audit(service):
    s = service
    bearer = s.signed()
    header = {"Authorization": "Bearer " + bearer}
    assert s.api.get(s.endpoint, headers=header).status_code == 401
    s.api.cookies.clear()
    assert s.api.get(s.endpoint, headers=list(header.items()) * 2).status_code == 401
    for changes in ({"scope": "human"}, {"agentic_principal_type": "human"},
                    {"exp": int(time.time()) + 600}, {"audience": [AUDIENCE, "other"]},
                    {"azp": s.security.settings.client_id}):
        assert s.api.get(s.endpoint, headers={"Authorization": "Bearer " + s.signed(**changes)}).status_code == 401
    assert s.api.get(s.endpoint, headers={"Authorization": "Bearer " + s.signed(azp="other")}).status_code == 404
    assert s.api.get(s.endpoint.replace(s.wid, str(uuid4())), headers=header).status_code == 404
    assert s.api.get(s.path, headers=header).status_code in (401, 403)
    # Even a human client/audience and API scope cannot turn a service into a reviewer.
    settings = s.security.settings
    marked = s.signed(audience=settings.audience, azp=settings.client_id, scope=settings.api_scope)
    assert s.api.get(s.path, headers={"Authorization": "Bearer " + marked}).status_code == 401
    result = s.api.get(s.endpoint, headers=header)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store", result.text
    assert set(result.json()) == {"id", "status", "version"} and result.json()["id"] == s.wid
    with s.factory() as session:
        events = session.query(SecurityAuditRow).filter_by(workspace_id=s.wid).all()
        assert any(e.action == "identity_service_read" and e.principal_id == s.who.id for e in events)
        assert all(bearer not in e.bindings_json for e in events)


def test_service_task_must_remain_in_exact_project(service):
    s = service
    base = f"/api/workspaces/{s.wid}"
    project = s.api.post(base + "/projects", headers=s.admin, json={
        "request_id": str(uuid4()), "name": "Review project"}).json()["id"]
    task = s.api.post(base + "/manual-tasks", headers=s.admin, json={
        "request_id": str(uuid4()), "title": "Check delivery", "expected_result": "Inspect the draft"}).json()["id"]
    link = f"/projects/{project}/tasks/{task}"
    assert s.api.put(base + link, headers=s.admin).status_code == 200
    grant = s.api.post(s.path, headers=s.admin, json={**s.request, "request_id": str(uuid4()),
        "operation": "project.task.read", "project_id": project, "task_id": task})
    assert grant.status_code == 201, grant.text
    gid = grant.json()["id"]
    who = replace(s.who, issued_at=int(time.time()))
    queued = s.authority.issue_read(who, s.wid, gid, "project.task.read", project_id=project, task_id=task)
    cookies = dict(s.api.cookies)
    s.api.cookies.clear()
    header = {"Authorization": "Bearer " + s.signed()}
    path = identity.SERVICE.format(workspace_id=s.wid, grant_id=gid) + link
    result = s.api.get(path, headers=header)
    assert result.status_code == 200, result.text
    assert set(result.json()) == {"id", "project_id", "state", "version"}
    assert s.api.get(path.replace(project, str(uuid4())), headers=header).status_code == 404
    s.api.cookies.update(cookies)
    assert s.api.delete(base + link, headers=s.admin).status_code == 204
    with pytest.raises(HTTPException) as exc, s.factory.begin() as session:
        queued(session, "native.project.task")
    assert exc.value.status_code == 404


@pytest.mark.parametrize("event", ["revoke", "expire", "member", "replay"])
def test_delegation_fences_queued_read(service, event, monkeypatch):
    s = service
    queued = s.authority.issue_read(s.who, s.wid, s.gid, OPERATION)
    if event == "revoke":
        revoked = s.api.post(f"{s.path}/{s.gid}/revoke", headers=s.admin, json={"expected_version": 1})
        assert revoked.status_code == 200 and not revoked.json()["enabled"]
    elif event == "expire":
        expired = int(time.time()) + 31
        monkeypatch.setattr(identity, "time", SimpleNamespace(time=lambda: expired))
    elif event == "member":
        assigned = s.api.put(f"/api/workspaces/{s.wid}/members", headers=s.admin,
                             json={"subject": SUBJECT, "role": "viewer"})
        assert assigned.status_code == 200, assigned.text
    else:
        with pytest.raises(HTTPException) as wrong, s.factory.begin() as session:
            queued(session, "native.project.task")
        assert wrong.value.status_code == 403
        with s.factory.begin() as session:
            intent, result = queued(session, "native.workspace.metadata")
        assert result["id"] == s.wid and intent.scope.expires_at <= s.who.expires_at
        for changes in ({"workspace_id": str(uuid4())}, {"operations": frozenset({"project.task.read"})},
                        {"audience": "other"}, {"run_id": str(uuid4())}, {"mission_id": str(uuid4())}):
            with pytest.raises(HTTPException) as invalid:
                s.authority.authorize_intent(replace(intent, scope=replace(intent.scope, **changes)))
            assert invalid.value.status_code == 403
    with pytest.raises(HTTPException) as denied, s.factory.begin() as session:
        queued(session, "native.workspace.metadata")
    assert denied.value.status_code == 403


def test_only_one_worker_can_consume_a_delegated_read(service):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    s = service
    queued = s.authority.issue_read(s.who, s.wid, s.gid, OPERATION)
    ready = Barrier(2, timeout=10)

    def consume():
        with s.factory.begin() as session:
            ready.wait()
            try:
                _, result = queued(session, "native.workspace.metadata")
                assert result["id"] == s.wid
                return 200
            except HTTPException as error:
                return error.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(consume) for _ in range(2)]
        assert sorted(future.result(timeout=15) for future in futures) == [200, 403]
