"""Creating a later formatted revision preserves the earlier reviewed artifact."""
from uuid import uuid4

from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked, dispatch_final
from test_security import grant, secured_client, signing_key  # noqa: F401
from test_task_document_returns import attachment, review
from test_task_native_execution import native_task, start_task  # noqa: F401


def test_new_document_revision_preserves_reviewed_bytes(native_task, signing_key, monkeypatch):
    api, factory, _, wid, task_url, task, documents, _ = native_task
    _, run = start_task(api, factory, wid, task_url + "/native-run", task)
    content = "## Draft\n\nUse <em>italics</em> in the displayed text.\n"
    dispatch_final(native_task, run, {"text_deliverable": content})
    body = attachment({"child": checked(api.get(task_url), 200), "turn_id": run["turn_id"], "content": content})
    original = checked(api.post(documents, json=body), 201)
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(factory.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (signed, _, token, _):
        grant(signed, token, wid, "revision-reviewer", "reviewer")
        signed.headers["Authorization"] = "Bearer " + token("revision-reviewer")
        verdict = checked(review(signed, documents, original), 201)
    later = checked(api.post(documents, json={**body, "request_id": str(uuid4()), "format": "text",
                                               "title": "Plain text draft", "filename": "draft.txt"}), 201)
    assert later["revision"] == original["revision"] + 1 and later["artifact_id"] != original["artifact_id"]
    assert later["review_version"] == 0 and later["latest_review"] is None
    reviewed = checked(api.get(f"{documents}/{original['id']}"), 200)
    assert reviewed["revision"] == original["revision"] and reviewed["artifact_id"] == original["artifact_id"]
    assert reviewed["latest_review"]["decision"] == verdict["decision"] == "accepted"
    for record in (later, reviewed):
        result = api.get(record["content_url"])
        assert result.status_code == 200 and result.content == content.encode()
        assert result.headers["content-disposition"].startswith("attachment;")
        assert result.headers["x-content-type-options"] == "nosniff"
