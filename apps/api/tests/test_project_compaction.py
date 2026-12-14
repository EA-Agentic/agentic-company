"""Reviewed excerpts stay private and bind the current Project executor generation."""
import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from agentic_company.chat_transcript import ChatTranscriptError, build_chat_transcript
from agentic_company.main import create_app
from agentic_company.db import make_session_factory
from test_chat_transcript import add_message_turn
from test_model_connections import master_key  # noqa: F401
from test_project_execution import enroll, thread
from test_run_references import configured


def test_project_excerpts_revalidate_after_executor_revocation_and_regrant(tmp_path, master_key, monkeypatch):
    api_url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    if api_url:
        monkeypatch.setenv("AGENTIC_COMPANY_EXPECTED_DB_ROLE", "agentic_company_api")
    app = create_app(api_url or f"sqlite:///{tmp_path}/project.db")
    with TestClient(app) as client:
        wid, agent, _ = configured(client)
        root = f"/api/workspaces/{wid}"
        project, config = enroll(client, root, "Research")
        path, _, cid = thread(client, root, agent, project)
        recent, _, _ = add_message_turn(client, wid, cid, "Preserve the current inventory.")
        target, _, _ = add_message_turn(client, wid, cid, "Summarize the prior work.")
        endpoint = path + "/compaction/" + target["id"]
        selection = {"first_recent_message_id": recent["id"], "excerpts": [{"index": 0, "start": 0, "end": 8}],
                     "current_constraints": "Use the reviewed inventory."}
        source = endpoint + "/source/" + recent["id"]
        assert client.get(source).status_code == 200
        preview = client.post(endpoint + "/preview", json=selection)
        assert preview.status_code == 200, preview.text
        pin = preview.json()["selection_sha256"]
        confirmed = client.post(endpoint, json={**selection, "request_id": str(uuid4()),
            "expected_selection_sha256": pin, "confirm_current_constraints": True})
        assert confirmed.status_code == 201, confirmed.text

        model_url = os.getenv("AGENTIC_COMPANY_TEST_DB_MODEL_URL")
        def rebuild():
            if model_url:
                engine, factory = make_session_factory(model_url, expected_role="agentic_company_model_worker")
                try:
                    with factory() as session:
                        return build_chat_transcript(session, wid, cid, "local-operator", target["id"])
                finally:
                    engine.dispose()
            with app.state.security.factory() as session:
                return build_chat_transcript(session, wid, cid, "local-operator", target["id"])

        assert rebuild().compaction_sha256 == pin
        executor = config + "/executors/local-operator"
        assert client.put(executor, json={"enabled": False, "expected_version": 1}).is_success
        assert client.get(source).status_code == 404
        with pytest.raises(ChatTranscriptError, match="COMPACTION_SCOPE_CHANGED"):
            rebuild()
        assert client.put(executor, json={"enabled": True, "expected_version": 2}).is_success
        assert client.post(endpoint + "/preview", json=selection).json()["selection_sha256"] != pin
        with pytest.raises(ChatTranscriptError, match="COMPACTION_SOURCE_CHANGED"):
            rebuild()
