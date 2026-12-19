"""A document review binds a specific output and survives independent revision races."""
from uuid import uuid4

from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked, dispatch_final
from test_security import grant, secured_client, signing_key, workspace  # noqa: F401
from test_task_document_returns import attachment
from test_task_native_execution import native_task, start_task  # noqa: F401
from test_workspace_invitations import parallel


def test_review_races_bind_exact_revision_and_actor(native_task, signing_key, monkeypatch):
    client, factory, _, wid, task_url, task, docs, _ = native_task
    _, admitted = start_task(client, factory, wid, task_url + "/native-run", task)
    content = "A stable fixture body shared across differently titled drafts."
    dispatch_final(native_task, admitted, {"text_deliverable": content})
    body = attachment({"child": checked(client.get(task_url), 200), "turn_id": admitted["turn_id"], "content": content})

    def create(title, **changes):
        return client.post(docs, json={**body, "request_id": str(uuid4()), "title": title, **changes})

    first, second = [checked(create(title), 201) for title in ("Initial findings", "Reviewable findings")]
    assert (first["revision"], second["revision"]) == (1, 2)
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(factory.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (reviewer, _, token, _):
        identity = grant(reviewer, token, wid, "revision-reviewer", "reviewer")
        auth = {"Authorization": "Bearer " + token("revision-reviewer")}
        review_url = f"{docs}/{second['id']}/reviews"
        request = {"request_id": str(uuid4()), "expected_revision": 2, "expected_sha256": second["content_sha256"],
                   "expected_review_version": 0, "decision": "request_changes", "feedback": "Add the inventory date.\nCite the source."}

        def review():
            return reviewer.post(review_url, json=request, headers=auth)

        for invalid in ("  ", "row\n" * 13, "not\x00valid"):
            assert reviewer.post(review_url, headers=auth, json={**request, "feedback": invalid}).status_code == 422
        first_feedback, repeated_feedback = parallel(review, review)
        output = checked(reviewer.get(f"{docs}/{second['id']}", headers=auth), 200)
        assert output["rework"] == {
            "output_id": second["id"], "revision": 2, "content_sha256": second["content_sha256"],
            "review_version": 1, "reviewer": identity,
            "unresolved_criteria": ["Add the inventory date.", "Cite the source."],
        }
        assert checked(first_feedback, 201) == checked(repeated_feedback, 201)
        assert reviewer.post(review_url, headers=auth, json={**request, "feedback": "Different feedback."}).status_code == 409
        for changes in ({"expected_sha256": "0"*64}, {"expected_revision": 3}, {"expected_review_version": 0}):
            stale = {**request, "request_id": str(uuid4()), "expected_review_version": 1, **changes}
            assert reviewer.post(review_url, headers=auth, json=stale).status_code == 409
        accepted = {**request, "request_id": str(uuid4()), "expected_review_version": 1,
                    "decision": "accepted", "feedback": "The evaluated revision is acceptable."}
        def accept():
            return reviewer.post(review_url, headers=auth, json=accepted)

        first_accept, repeated_accept, next_draft = parallel(accept, accept, lambda: create("Newer draft"))
        assert checked(first_accept, 201) == checked(repeated_accept, 201)
        third = checked(next_draft, 201)
        assert third["revision"] == 3 and third["artifact_id"] != second["artifact_id"]
        assert third["content_sha256"] == second["content_sha256"]
        assert third["rework"] is None
        assert checked(reviewer.get(f"{docs}/{second['id']}", headers=auth), 200)["rework"] is None
        assert third["latest_review"] is None and third["review_version"] == 0
        assert reviewer.post(f"{docs}/{third['id']}/reviews", headers=auth, json=accepted).status_code == 409
        history = checked(reviewer.get(review_url, headers=auth), 200)["items"]
        assert [(row["reviewer"], row["expected_revision"], row["feedback"], row["decision"]) for row in history] == [
            (identity, 2, request["feedback"], "request_changes"), (identity, 2, accepted["feedback"], "accepted")]
        assert checked(reviewer.get(f"{docs}/{third['id']}/reviews", headers=auth), 200)["items"] == []
        outputs = checked(reviewer.get(f"/api/workspaces/{wid}/deliveries", params={"task_id": task["id"]},
                                       headers=auth), 200)["items"]
        exact = next(row for row in outputs if row["output_ref"] == "document:" + second["id"])
        assert exact["review"]["kind"] == "document_revision"
        assert exact["review"]["decision"] == "accepted"
        assert exact["review"]["artifact_sha256"] == second["content_sha256"]
        assert exact["release_ready"] is False
        private = checked(create("Private draft", visibility="private", confirm_workspace_visibility=False), 201)
        private_review = {**accepted, "request_id": str(uuid4()), "expected_revision": private["revision"],
                          "expected_review_version": 0}
        assert reviewer.post(f"{docs}/{private['id']}/reviews", headers=auth, json=private_review).status_code == 404
        other = workspace(reviewer, token, "Independent document review scope")
        grant(reviewer, token, other, "revision-reviewer", "reviewer")
        assert reviewer.post(review_url.replace(wid, other), headers=auth, json=accepted).status_code == 404
        grant(reviewer, token, wid, "revision-reviewer", "viewer")
        assert reviewer.post(review_url, headers=auth, json=accepted).status_code == 403
