"""Private, explicitly quoted Agent tests using the real queue and an offline transport."""
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from agentic_company.agent_test_policy import AGENT_TEST_PROMPT
from agentic_company.chat_model_worker import ChatModelWorker
from agentic_company.conversation_context import ConversationAuthoritySettings
from agentic_company.main import create_app
from test_chat_dispatch import result
from test_chat_execution_path import configure, configure_dispatch
from test_model_connections import master_key  # noqa: F401
from test_model_profiles import profile
from test_model_runs import setup
from test_security import secured, signing_key, workspace, grant  # noqa: F401


def prepare(client, wid, agent, headers=None):
    base = f"/api/workspaces/{wid}/conversations"
    created = client.post(base, headers=headers, json={"request_id": str(uuid4()), "title": "Synthetic",
                          "agent_id": agent, "test_agent_version": 1})
    assert created.status_code == 201, created.text
    path = base + "/" + created.json()["id"]
    message = client.post(path + "/messages", headers=headers, json={
        "request_id": str(uuid4()), "content": AGENT_TEST_PROMPT})
    assert message.status_code == 201, message.text
    turn = client.post(path + "/turns", headers=headers, json={
        "request_id": str(uuid4()), "message_id": message.json()["id"]})
    assert turn.status_code == 201, turn.text
    tid = turn.json()["id"]
    return path, path + "/turns/" + tid, path + "/readiness?output_tokens=10&turn_id=" + tid


def confirm(quote):
    assert quote["model_call_limit"] == 1 and quote["ready"]
    return {"expected_capacity_revision": quote["capacity_revision"],
            "expected_price_revision": quote["price_revision"],
            "confirm_max_reservation_microusd": quote["max_reservation_microusd"],
            "expected_context_sha256": quote["context_sha256"],
            "expected_test_quote_sha256": quote["test_quote_sha256"], "output_tokens": quote["output_tokens"]}


@pytest.fixture
def configured(tmp_path, master_key):
    url = f"sqlite:///{tmp_path / 'sessions.db'}"
    with TestClient(create_app(url)) as client:
        wid, agent, connections, provider, model = setup(client)
        configure_dispatch(client, wid, provider, model)
        yield client, wid, agent, connections, provider, model, url


def test_equal_cost_model_change_requires_new_consent(configured):
    client, wid, agent, connections, provider, model, _ = configured
    path, turn, ready = prepare(client, wid, agent)
    first = client.get(ready).json()
    assert first["test_model_id"] == model["model_id"]
    next_model = client.post(connections + "/" + provider["id"] + "/models", json={
        **profile(), "name": "Second", "model_id": "synthetic/second"}).json()
    configure(client, wid, provider, next_model, context_tokens=4096)
    assert client.put(connections + "/agent-bindings/" + agent, json={
        "model_id": next_model["id"], "expected_version": 1,
        "expected_model_version": 1, "expected_connection_version": 1}).is_success
    second = client.get(ready).json()
    assert first["max_reservation_microusd"] == second["max_reservation_microusd"]
    assert first["test_quote_sha256"] != second["test_quote_sha256"]
    assert client.post(turn + "/start", json=confirm(first)).status_code == 409
    assert client.get(path + "/turns").json()["items"][0]["run_id"] is None
    assert client.post(turn + "/start", json=confirm(second)).status_code == 202
    assert client.get(turn + "/run").json()["test_model_id"] == next_model["model_id"]


def test_test_session_denies_unquoted_authority_and_additional_messages(configured):
    client, wid, agent, *_ = configured
    path, turn, ready = prepare(client, wid, agent)
    original = confirm(client.get(ready).json())
    for change in ({"output_tokens": 257}, {"model_preset": "vision"},
                   {"tool_grant_id": str(uuid4()), "confirm_workspace_read": True},
                   {"save_proposed_task": True}, {"expected_test_quote_sha256": None}):
        assert client.post(turn + "/start", json={**original, **change}).status_code == 409
    assert not client.get(ready + "&tool_grant_id=" + str(uuid4())).json()["ready"]
    assert client.post(path + "/messages", json={"request_id": str(uuid4()), "content": "Other"}).status_code == 422
    assert client.post(path + "/messages", json={
        "request_id": str(uuid4()), "content": AGENT_TEST_PROMPT}).status_code == 409
    assert client.get(path + "/turns").json()["items"][0]["run_id"] is None


@pytest.mark.parametrize("timeout", [False, True])
def test_one_native_dispatch_and_private_cost_receipt(configured, timeout):
    client, wid, agent, _, _, model, url = configured
    path, turn, ready = prepare(client, wid, agent)
    payload = confirm(client.get(ready).json())
    start = client.post(turn + "/start", json=payload)
    assert start.status_code == 202, start.text
    assert client.post(turn + "/start", json=payload).json()["run_id"] == start.json()["run_id"]
    assert client.post(turn + "/start", json={**payload, "expected_test_quote_sha256": "f" * 64}).status_code == 409
    calls = []

    def provider(base_url, key, body, *, timeout_seconds):
        calls.append(body)
        if timeout:
            raise TimeoutError("Synthetic timeout")
        return result(model["model_id"])

    worker = ChatModelWorker(url, ConversationAuthoritySettings("local"), send=provider)
    try:
        assert worker.run_once()
        assert not worker.run_once()
    finally:
        worker.engine.dispose()
    assert len(calls) == 1 and not calls[0].get("tools")
    observed = client.get(turn + "/run").json()
    assert observed["id"] == start.json()["run_id"]
    assert observed["test_model_id"] == model["model_id"]
    assert observed["native"]["input_refs"]["context_sha256"] == payload["expected_context_sha256"]
    assert observed["tool_calls"] == []
    saved = client.get(path + "/turns").json()["items"][0]
    if timeout:
        assert observed["state"] == "unknown" and not saved["response_available"]
        assert observed["reservation"]["actual_microusd"] is None
        assert observed["reservation"]["state"] == "reserved"
    else:
        assert saved["response_text"] == "A recorded answer"
        assert observed["reservation"]["actual_microusd"] == 7


def test_administrator_cannot_inspect_another_actors_test(secured, master_key):
    client, _, token, _ = secured
    wid = workspace(client, token)
    admin = {"Authorization": "Bearer " + token("admin")}
    agent = client.post(f"/api/workspaces/{wid}/organization/agents", headers=admin,
                        json={"name": "Fixture", "role": "Tester"}).json()["id"]
    grant(client, token, wid, "editor", "editor")
    editor = {"Authorization": "Bearer " + token("editor")}
    path, turn, ready = prepare(client, wid, agent, editor)
    assert client.get(ready, headers=editor).json()["setup_blocker"] == "MODEL_NOT_CONFIGURED"
    for endpoint in (path, path + "/messages", turn + "/run", ready):
        assert client.get(endpoint, headers=admin).status_code == 404


@pytest.mark.parametrize("change", ["profile", "budget"])
def test_profile_or_budget_change_blocks_previously_quoted_test(configured, change):
    client, wid, agent, connections, *_ = configured
    path, turn, ready = prepare(client, wid, agent)
    payload = confirm(client.get(ready).json())
    if change == "profile":
        update = client.put(f"/api/workspaces/{wid}/organization/agents/{agent}",
                            json={"expected_version": 1, "role": "Updated role"})
    else:
        update = client.put(connections + "/budget-policy/current",
                            json={"expected_version": 2, "limit_microusd": 1})
    assert update.is_success, update.text
    assert client.post(turn + "/start", json=payload).status_code == 409
    assert not client.get(ready).json()["ready"]
    assert client.get(path + "/turns").json()["items"][0]["run_id"] is None


def test_editor_quote_and_receipt_do_not_expose_admin_binding(secured, master_key):
    client, _, token, _ = secured
    wid = workspace(client, token)
    admin = {"Authorization": "Bearer " + token("admin")}
    client.headers.update(admin)
    try:
        _, agent, _, provider, model = setup(client, wid=wid)
        configure_dispatch(client, wid, provider, model)
        grant(client, token, wid, "editor", "editor")
    finally:
        client.headers.pop("Authorization")
    editor = {"Authorization": "Bearer " + token("editor")}
    path, turn, ready = prepare(client, wid, agent, editor)
    quoted = client.get(ready, headers=editor).json()
    assert not quoted["details_available"] and "test_model_id" not in quoted
    assert quoted["recipient_name"] == provider["name"]
    assert client.post(turn + "/start", json=confirm(quoted), headers=editor).status_code == 202
    receipt = client.get(turn + "/run", headers=editor)
    assert receipt.is_success and "test_model_id" not in receipt.json()
    assert model["model_id"] not in receipt.text
    assert client.get(turn + "/run", headers=admin).status_code == 404
    assert client.get(path + "/messages", headers=admin).status_code == 404
