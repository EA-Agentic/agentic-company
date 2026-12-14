"""Document imports retain live authority on the Knowledge projections."""
from uuid import uuid4

from fastapi import HTTPException
import pytest
from sqlalchemy import select, text

from agentic_company.db import KnowledgeRevisionRow, NativeDecisionRow
from agentic_company.knowledge_origin import require_knowledge_origin
from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked, dispatch_final
from test_task_document_returns import attachment
from test_task_native_execution import native_task, start_task  # noqa: F401


def test_imported_document_knowledge_revalidates_its_origin(native_task):
    api, factory, worker, wid, task_url, task, documents, _ = native_task
    _, run = start_task(api, factory, wid, task_url + "/native-run", task)
    content = "Inventory schedule for the spring collection."
    dispatch_final(native_task, run, {"text_deliverable": content})
    body = attachment({"child": checked(api.get(task_url), 200), "turn_id": run["turn_id"], "content": content})
    document = checked(api.post(documents, json=body), 201)
    base = f"/api/workspaces/{wid}/knowledge"
    import_id = str(uuid4())
    imported = checked(api.post(base + "/sources/from-artifact", json={
        "request_id": import_id, "artifact_id": document["artifact_id"], "title": "Inventory schedule",
    }), 201)
    source = base + "/sources/" + imported["id"]
    assert checked(api.get(source), 200)["content"] == content
    hits = checked(api.get(base + "/search", params={"q": "Inventory schedule"}), 200)["items"]
    hit, = hits
    claim = {key: hit[key] for key in ("source_id", "revision", "content_sha256", "start", "end", "quote")}
    assert checked(api.post(base + "/citations/verify", json=claim), 200)["verified"]
    assert checked(api.get(base + "/search", params={
        "q": "Inventory schedule", "workspace_only": True,
    }), 200)["items"] == []
    with worker() as session:
        revision = session.scalar(select(KnowledgeRevisionRow).where(
            KnowledgeRevisionRow.workspace_id == wid, KnowledgeRevisionRow.source_id == imported["id"]))
        with pytest.raises(HTTPException) as unavailable:
            require_knowledge_origin(session, revision, None)
        assert unavailable.value.status_code == 404
        if session.get_bind().dialect.name == "postgresql":
            assert not session.scalar(text("SELECT has_table_privilege('mission_document_outputs', 'SELECT')"))
            with pytest.raises(HTTPException) as withheld:
                require_knowledge_origin(session, revision, "local-operator")
            assert withheld.value.status_code == 404
    with factory.begin() as session:
        receipt = session.get(NativeDecisionRow, (wid, run["turn_id"]))
        receipt.decision_sha256 = "0" * 64
    for url in (source, source + "/revisions/1", source + "/export?expected_version=1&expected_revision=1"):
        assert api.get(url).status_code == 404
    assert api.post(base + "/citations/verify", json=claim).status_code == 404
    assert api.post(source + "/revisions", json={
        "request_id": import_id, "expected_version": 1, "content": content,
    }).status_code == 404
    for query in ("Inventory schedule", "collection inventory"):
        assert checked(api.get(base + "/search", params={"q": query}), 200)["items"] == []
