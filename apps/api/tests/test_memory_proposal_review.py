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
        if decision == "rejected":
            assert row["memory_record_id"] is None
        else:
            record_url = base + "/" + row["memory_record_id"]
            record = client.get(record_url).json()
            assert record["visibility"] == "private" and record["confidence_basis"] == "model_suggested"
            assert record["content"] == body.get("edited_content", proposed["content"])
            assert client.delete(record_url, params={"expected_version": 1}).status_code == 204
            forgotten = client.post(route, json=body).json()
            assert forgotten["state"] == "forgotten" and forgotten["memory_record_id"] is None
        assert client.get(base).json()["items"] == []
