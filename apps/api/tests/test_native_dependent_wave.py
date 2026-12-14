"""Consume an independently reviewed native producer on the existing Mission wave."""
from uuid import uuid4

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment, review
from test_task_native_execution import native_task, start_task  # noqa: F401


@pytest.mark.parametrize("native_task", ["typed_evidence"], indirect=True)
@pytest.mark.parametrize("withdraw", ["none", "before-send", "after-send"])
def test_synthesis_consumes_only_current_reviewed_native_document(native_task, withdraw):
    api, db, workers, wid, producer_url, producer, docs, model = native_task
    tasks = producer_url.rsplit("/", 1)[0]
    target = next(item for item in api.get(tasks).json() if item["task_key"] == "reviewed-document")
    target_url = tasks + "/" + target["id"]
    assigned = api.post(target_url + "/assign", json={"expected_version": target["version"], "agent_id": producer["owner_agent_id"]})
    assert assigned.status_code == 200, assigned.text
    request = {"expected_task_version": assigned.json()["version"], "output_tokens": 128}
    quote_url = target_url + "/native-run/quote"
    assert api.post(quote_url, json=request).status_code == 409
    _, source = start_task(api, db, wid, producer_url + "/native-run", producer)
    response = answer(model)
    content = "The baseline contains thirty verified observations."
    response["choices"][0]["message"]["content"] = content
    result = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, source["run_id"], send=lambda *a, **k: response)
    assert result.state == "completed", result
    created = api.post(docs, json=attachment({"child": api.get(producer_url).json(), "turn_id": source["turn_id"], "content": content}))
    assert created.status_code == 201, created.text
    document = created.json()
    assert api.post(quote_url, json=request).status_code == 409
    first_review = review(api, docs, document)
    assert first_review.status_code == 201, first_review.text
    quoted = api.post(quote_url, json=request)
    assert quoted.status_code == 200, quoted.text
    quote = quoted.json()
    confirmation = {**request, "request_id": str(uuid4()), "expected_quote_sha256": quote["quote_sha256"],
                    "confirm_reservation_amount": quote["reservation_amount"], "budget_unit": quote["budget_unit"],
                    "confirm_provider_send": True}
    payload = {"tasks": [{"task_id": target["id"], "confirmation": confirmation}]}
    admitted = api.post(tasks + "/native-wave", json=payload)
    assert admitted.status_code == 202, admitted.text
    run = admitted.json()["admissions"][0]
    repeated = api.post(tasks + "/native-wave", json=payload)
    assert repeated.status_code == 202 and repeated.json()["admissions"][0]["run_id"] == run["run_id"]

    def revoke():
        changed = review(api, docs, {**document, "review_version": first_review.json()["review_version"]}, decision="rejected")
        assert changed.status_code == 201, changed.text

    if withdraw == "before-send":
        revoke()
    calls = []

    def synthesize(url, credential, body, **kwargs):
        calls.append(run["run_id"])
        assert any(content in part.get("content", "") for part in body["messages"]), body["messages"]
        if withdraw == "after-send":
            revoke()
        return answer(model)

    outcome = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, run["run_id"], send=synthesize)
    assert calls == ([] if withdraw == "before-send" else [run["run_id"]])
    status = api.get(target_url + "/native-run").json()
    assert outcome.state == ("blocked" if withdraw == "before-send" else "completed"), outcome
    if withdraw == "none":
        assert status["response_sha256"] and not status["blocker"]
    else:
        assert status["blocker"] == "TASK_NATIVE_CHANGED" and status["response_sha256"] is None
    assert status["settlement_state"] == "settled"
