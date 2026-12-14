"""Exercise exact configuration history against a native Run and current group membership."""

from uuid import uuid4

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_security import signing_key  # noqa: F401
from test_task_native_execution import native_task, start_task  # noqa: F401
from test_workspace_invitations import browser_member, oidc_workspace  # noqa: F401


def ok(response):
    assert response.is_success, response.text
    return response.json()


def test_completed_run_retains_exact_original_agent_revision(native_task):
    client, factory, worker, wid, task_url, task, _, model = native_task
    _, admitted = start_task(client, factory, wid, task_url + "/native-run", task)
    workspace = f"/api/workspaces/{wid}"
    inspection = f"{workspace}/conversations/{admitted['conversation_id']}/turns/{admitted['turn_id']}/run"
    first = ok(client.get(inspection))["configuration_pin"]
    agent = first["identity"]["agent"]
    assert first["identity"]["run_id"] == admitted["run_id"]
    path = f"{workspace}/organization/agents/{agent['resource_id']}"
    revision_number = agent["revision_number"]
    original = ok(client.get(f"{path}/revisions/{revision_number}"))
    assert all(original[key] == value for key, value in agent.items())

    calls = []

    def provider_reply(_url, _key, payload, **_kwargs):
        calls.append(payload)
        return answer(model)

    outcome = dispatch_reserved_chat_run(
        worker, SecuritySettings(), wid, admitted["run_id"], send=provider_reply
    )
    assert outcome.state == "completed" and len(calls) == 1
    assert ok(client.get(task_url + "/native-run"))["settlement_state"] == "settled"
    updated = ok(
        client.put(path, json={"role": "Updated after settlement", "expected_version": revision_number})
    )
    comparison = ok(
        client.get(
            path + "/revision-diff",
            params={"from_version": revision_number, "to_version": updated["version"]},
        )
    )
    assert comparison["from"] == agent
    assert comparison["to"]["content_sha256"] != agent["content_sha256"]
    assert ok(client.get(inspection))["configuration_pin"] == first


def test_directory_viewer_history_is_withdrawn_on_current_membership_block(oidc_workspace):
    ctx = oidc_workspace
    policy = ctx.url + "/identity/managed-mapping"
    with browser_member(ctx, "admin") as admin:
        proposal = {
            "issuer": ctx.app.state.security.settings.issuer,
            "version": 1,
            "rules": [{"kind": "group", "value": "/Historians", "role": "viewer"}],
        }
        preview = ok(admin.post(ctx.url + "/identity/mapping-preview", json=proposal))
        ok(
            admin.put(
                policy,
                json={**proposal, "enabled": True, "expected_proposal_sha256": preview["proposal_sha256"]},
            )
        )
        agents = ctx.url + "/organization/agents"
        agent = ok(admin.post(agents, json={"name": "History verification", "role": "First role"}))
        path = f"{agents}/{agent['id']}"
        ok(admin.put(path, json={"role": "Second role", "expected_version": 1}))
        ctx.identity["override"] = {"groups": ["/Historians"], "resource_access": {}}
        with browser_member(ctx, "historian-" + uuid4().hex) as member:
            params = {"from_version": 1, "to_version": 2}
            diff = ok(member.get(path + "/revision-diff", params=params))
            assert diff["changes"] == [{"field": "role", "before": "First role", "after": "Second role"}]
            pid = ok(admin.get(policy + "/members"))["items"][0]["principal_id"]
            ok(admin.put(f"{policy}/members/{pid}", json={"blocked": True, "expected_version": 0}))
            for endpoint, query in [
                ("/revisions/1", {}),
                ("/revision-diff", params),
                ("/revision-dependencies", {"version": 1}),
            ]:
                denied = member.get(path + endpoint, params=query)
                assert denied.status_code in {403, 404}
                assert diff["from"]["content_sha256"] not in denied.text and "First role" not in denied.text
            assert ok(admin.get(path + "/revision-diff", params=params)) == diff
