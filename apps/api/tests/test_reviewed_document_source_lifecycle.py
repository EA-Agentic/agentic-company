"""Preserve an immutable Task document and recheck its underlying source."""
from uuid import uuid4

import pytest

from agentic_company.mission_delivery_models import MissionDocumentOutputRow
from test_managed_artifacts import upload
from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked, continued_task, dispatch_final
from test_task_document_returns import attachment
from test_task_native_execution import native_task  # noqa: F401


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
def test_exact_document_replay_conflict_and_source_withdrawal(native_task):
    api, db, _, wid, task_url, _, docs, _ = native_task
    _, child = continued_task(native_task)
    content = "A research draft with a recorded source."
    dispatch_final(native_task, child, {"text_deliverable": content})
    body = attachment({"child": checked(api.get(task_url), 200), "turn_id": child["turn_id"], "content": content})
    document = checked(api.post(docs, json=body), 201)
    assert checked(api.post(docs, json=body), 201)["artifact_id"] == document["artifact_id"]
    for change in ({"expected_response_sha256": "0"*64}, {"title": "Changed recorded scope"}):
        assert api.post(docs, json={**body, **change}).status_code == 409
    artifact_url = f"/api/workspaces/{wid}/artifacts"
    same_bytes = checked(upload(api, wid, content.encode(), name="independent.txt"), 201)
    assert same_bytes["id"] != document["artifact_id"]
    contracts = checked(api.get(task_url.rsplit("/tasks/", 1)[0] + "/contracts"), 200)
    ref = contracts["items"][0]["contract"]["source_refs"][0]
    assert api.delete(f"{artifact_url}/{ref['object_id']}").status_code == 204
    detail = checked(api.get(f"{docs}/{document['id']}"), 200)
    assert detail["availability"] == "unavailable" and detail["content_url"] is None and detail["source_refs"] is None
    assert api.get(f"{artifact_url}/{document['artifact_id']}/content").status_code in {404, 409}
    assert api.post(docs, json={**body, "request_id": str(uuid4())}).status_code == 409
    ordinary = api.get(f"{artifact_url}/{same_bytes['id']}/content")
    assert ordinary.status_code == 200 and ordinary.content == content.encode()
    with db() as session:
        assert session.query(MissionDocumentOutputRow).filter_by(workspace_id=wid, task_id=child["task_id"]).count() == 1
