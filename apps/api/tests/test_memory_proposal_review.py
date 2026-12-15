"""Private proposal decisions remain tied to their owner and exact settled reply."""
import hashlib
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from agentic_company.chat_model_worker import ChatModelWorker
from agentic_company.conversation_context import ConversationAuthoritySettings
from agentic_company.main import create_app
from test_chat_dispatch import result
from test_chat_execution_path import configure_dispatch, start_body
from test_model_connections import master_key  # noqa: F401
from test_model_run_results import prepared_turn
from test_model_runs import setup


@pytest.mark.parametrize("decision", ["accepted", "edited", "rejected"])
def test_proposal_review_and_forget_do_not_reinsert_text(tmp_path, master_key, decision):
    url = f"sqlite:///{tmp_path}/proposal.db"
    with TestClient(create_app(url)) as client:
        wid, agent, _, provider, model = setup(client)
        configure_dispatch(client, wid, provider, model)
        conv, turns, turn, _ = prepared_turn(client, wid, agent)
        quote = client.get(f"/api/workspaces/{wid}/conversations/{conv['id']}/readiness").json()
        assert client.post(f"{turns}/{turn['id']}/start", json=start_body(quote)).status_code == 202
        worker = ChatModelWorker(url, ConversationAuthoritySettings("local"),
                                send=lambda *args, **kwargs: result(model["model_id"]))
        try:
            assert worker.run_once()
        finally:
            worker.engine.dispose()
        source = "A recorded answer"
        base = f"/api/workspaces/{wid}/memory"
        create = {"request_id": str(uuid4()), "kind": "fact", "source_turn_id": turn["id"],
                  "source_response_sha256": hashlib.sha256(source.encode()).hexdigest(),
                  "start": 2, "end": len(source)}
        staged = client.post(base + "-proposals", json=create)
        assert staged.status_code == 201, staged.text
        proposed = staged.json()
        assert proposed["content"] == "recorded answer" and proposed["state"] == "pending"
        assert client.post(base + "-proposals", json=create).json() == proposed
        duplicate = client.post(base + "-proposals", json={**create, "request_id": str(uuid4())})
        assert duplicate.json() == proposed
        assert client.post(base + "-proposals", json={**create, "start": 0}).status_code == 409
        assert len(client.get(base + "-proposals").json()["items"]) == 1
        assert client.get(base).json()["items"] == []
        route = f"{base}-proposals/{proposed['id']}/decision"
        body = {"request_id": str(uuid4()), "proposal_sha256": proposed["proposal_sha256"],
                "decision": decision, "confirm": True}
        if decision == "edited":
            body["edited_content"] = "Reviewed wording"
        assert client.post(route, json={**body, "visibility": "workspace"}).status_code == 422
        saved = client.post(route, json=body)
        assert saved.is_success, saved.text
        row = saved.json()
        assert row["state"] == decision and row["content"] is None
        assert client.post(route, json=body).json() == row
        assert client.post(route, json={**body, "request_id": str(uuid4())}).status_code == 409
        if decision == "rejected":
            assert row["memory_record_id"] is None
        else:
            record_url = base + "/" + row["memory_record_id"]
            record = client.get(record_url).json()
            assert record["visibility"] == "private" and record["confidence_basis"] == "model_suggested"
            assert record["content"] == body.get("edited_content", proposed["content"])
            preview = f"/api/workspaces/{wid}/context-preview"
            claims = {"memory": [{"record_id": record["id"], "revision": record["revision"],
                                  "content_sha256": record["content_sha256"]}]}
            selected = client.post(preview, json=claims)
            assert selected.is_success, selected.text
            assert [item["text"] for item in selected.json()["items"]] == [record["content"]]
            assert selected.json()["model_context_granted"] is False
            assert client.delete(record_url, params={"expected_version": 1}).status_code == 204
            assert client.post(preview, json=claims).status_code == 404
            forgotten = client.post(route, json=body).json()
            assert forgotten["state"] == "forgotten" and forgotten["memory_record_id"] is None
        assert client.get(base).json()["items"] == []


def test_revoking_grounded_source_blocks_pending_proposal_without_overwriting_existing_note(tmp_path, master_key):
    from test_run_references import configured, selection

    url = f"sqlite:///{tmp_path}/revoked.db"
    with TestClient(create_app(url)) as client:
        wid, agent, model = configured(client)
        source_id, record_id, claims = selection(client, wid)
        base = f"/api/workspaces/{wid}"
        conversation, turns, turn, _ = prepared_turn(client, wid, agent)
        quote = client.get(f"{base}/conversations/{conversation['id']}/readiness").json()
        started = client.post(f"{turns}/{turn['id']}/start", json={
            **start_body(quote), "selected_references": claims, "confirm_reference_send": True})
        assert started.status_code == 202, started.text

        def send(*args, **kwargs):
            payload = result(model["model_id"])
            payload["choices"][0]["message"]["content"] = '{"state":"answered","answer":"Open today.","citations":[1]}'
            return payload

        worker = ChatModelWorker(url, ConversationAuthoritySettings("local"), send=send)
        try:
            assert worker.run_once()
        finally:
            worker.engine.dispose()
        proposals = base + "/memory-proposals"
        staged = client.post(proposals, json={"request_id": str(uuid4()), "kind": "fact",
            "source_turn_id": turn["id"], "source_response_sha256": hashlib.sha256(b"Open today.").hexdigest(),
            "start": 0, "end": len("Open today.")})
        assert staged.status_code == 201, staged.text
        assert client.delete(f"{base}/knowledge/sources/{source_id}", params={"expected_version": 1}).status_code == 204
        pending, = client.get(proposals).json()["items"]
        assert pending["state"] == "source_unavailable" and pending["content"] is None
        response = client.post(f"{proposals}/{pending['id']}/decision", json={
            "request_id": str(uuid4()), "proposal_sha256": pending["proposal_sha256"],
            "decision": "accepted", "confirm": True})
        assert response.status_code == 409, response.text
        existing, = client.get(base + "/memory").json()["items"]
        assert existing["id"] == record_id and existing["content"] == "Warehouse closes at five"


def test_stale_summary_confirmation_cannot_reinsert_forgotten_memory(tmp_path, master_key):
    with TestClient(create_app(f"sqlite:///{tmp_path}/summary.db")) as client:
        wid, agent, *_ = setup(client)
        conv, _, turn, _ = prepared_turn(client, wid, agent)
        base = f"/api/workspaces/{wid}/memory"
        selection = {"conversation_id": conv["id"], "excerpts": [
            {"message_id": turn["message_id"], "start": 0, "end": 7}]}
        preview = client.post(base + "/summaries/preview", json=selection)
        assert preview.is_success, preview.text
        confirmation = {**selection, "expected_summary_sha256": preview.json()["summary_sha256"],
                        "request_id": str(uuid4()), "confirm_private_summary": True}
        saved = client.post(base + "/summaries", json=confirmation)
        assert saved.status_code == 201, saved.text
        rid = saved.json()["id"]
        assert client.delete(f"{base}/{rid}", params={"expected_version": 1}).status_code == 204
        assert client.post(base + "/summaries", json=confirmation).status_code == 409
        edit = {**confirmation, "request_id": str(uuid4()), "expected_version": 1}
        assert client.post(f"{base}/summaries/{rid}/revisions", json=edit).status_code == 409
        assert client.get(base).json()["items"] == []
