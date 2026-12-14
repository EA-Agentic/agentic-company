"""Exercise a reviewed child document through the normal parent consultation entry point."""

import os
from uuid import uuid4

import pytest

from agentic_company.db import CollaborationRequestRow, MissionTaskRow, make_session_factory
from agentic_company.collaboration_worker import process_one

from test_task_native_execution import native_task, start_task  # noqa: F401
from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment, delegation, review  # noqa: F401


def approved_return(delegation):
    api, docs, parent = delegation["client"], delegation["documents"], delegation["parent_url"]
    child = delegation["child"]
    created = api.post(docs, json=attachment(delegation))
    assert created.status_code == 201, created.text
    doc = created.json()
    accepted = review(api, docs, doc)
    assert accepted.status_code == 201, accepted.text
    state = api.get(parent).json()
    link = delegation["collaboration"]
    returned = api.post(
        f"{parent}/interactions/{link}/document-return",
        json={
            "request_id": str(uuid4()),
            "output_id": doc["id"],
            "expected_revision": doc["revision"],
            "expected_sha256": doc["content_sha256"],
            "expected_review_version": 1,
            "confirm": True,
            "parent_version": state["version"],
            "child_version": child["version"],
        },
    )
    assert returned.status_code == 201, returned.text
    current = api.get(parent).json()
    assert current["waiting_for_delegated_child_ids"] == []
    return api, parent, child, link, current, doc, returned.json()


def admit_consultation(delegation, *, check_replay=True):
    api, parent, child, link, current, _, receipt = approved_return(delegation)
    payload = {
        "expected_version": current["version"],
        "request_key": str(uuid4()),
        "to_agent_id": child["owner_agent_id"],
        "purpose": "Use the exact reviewed child document reference",
        "expected_result": "Provide parent follow-up against that exact document",
        "delegation_return_id": link,
        "expected_document_receipt_sha256": receipt["receipt_sha256"],
    }
    consult_url = parent + "/consult"
    wrong = {**payload, "expected_document_receipt_sha256": "0" * 64}
    assert api.post(consult_url, json=wrong).status_code == 409
    admitted = api.post(consult_url, json=payload)
    assert admitted.status_code == 202, admitted.text
    cid = admitted.json()["collaboration_id"]
    if check_replay:
        assert api.post(consult_url, json=payload).json()["collaboration_id"] == cid
    assert api.post(consult_url, json=wrong).status_code == 409
    return child, cid, receipt


@pytest.mark.parametrize("change", ["none", "before-claim", "before-publication"])
def test_parent_consultation_uses_exact_reviewed_document(delegation, change):
    child, cid, receipt = admit_consultation(delegation)
    factory = delegation["factory"]

    def withdraw():
        with factory.begin() as s:
            s.get(MissionTaskRow, child["id"]).version += 1

    if change == "before-claim":
        withdraw()
    observed = []

    def advise(rid, context):
        assert rid == cid
        observed.append(context["delegated_return"])
        if change == "before-publication":
            withdraw()
        return {
            "answer": "A bounded follow-up from the reviewed child document.",
            "uncertainty": "Independent review is still required.",
        }

    pg = os.getenv("AGENTIC_COMPANY_TEST_DB_ADVISORY_URL")
    engine = None
    if pg:
        engine, worker = make_session_factory(pg, expected_role="agentic_company_advisory_worker")
    else:
        worker = factory
    try:
        assert process_one(worker, "sqlite:///unused", adviser=advise) is (change != "before-claim")
    finally:
        if engine:
            engine.dispose()
    with factory() as s:
        recorded = s.get(CollaborationRequestRow, cid)
        assert recorded.state == ("answered" if change == "none" else "invalid")
        assert bool(recorded.response) is (change == "none")
    expected = {
        "child_task_id": child["id"],
        "receipt_sha256": receipt["receipt_sha256"],
        "answer": delegation["content"],
    }
    assert observed == ([] if change == "before-claim" else [expected])


@pytest.mark.parametrize("change", ["project", "recipient", "child-version"])
def test_parent_withholds_previously_accepted_document_when_scope_changes(delegation, change):
    api, parent, child, link, _, doc, receipt = approved_return(delegation)
    if change == "project":
        root = f"/api/workspaces/{delegation['wid']}/projects"
        created = api.post(root, json={"name": "Independent scope", "request_id": str(uuid4())})
        assert created.status_code == 201, created.text
        linked = api.put(f"{root}/{created.json()['id']}/tasks/{child['id']}")
        assert linked.is_success, linked.text
    else:
        # Simulate the recorded recipient lifecycle or Task revision changing after handoff.
        with delegation["factory"].begin() as session:
            if change == "recipient":
                session.get(CollaborationRequestRow, link).state = "pending"
            else:
                session.get(MissionTaskRow, child["id"]).version += 1
    refreshed = api.get(parent)
    assert refreshed.status_code == 200 and refreshed.json()["waiting_for_delegated_child_ids"] == [
        child["id"]
    ]
    links = api.get(parent + "/interactions")
    assert links.status_code == 200
    assert receipt["receipt_sha256"] not in links.text and doc["content_sha256"] not in links.text


@pytest.mark.parametrize("change", ["none", "before-reservation", "after-send"])
def test_model_bridge_rechecks_parent_document(delegation, monkeypatch, change):
    import json
    from sqlalchemy import select
    from agentic_company import collaboration_worker
    from agentic_company.advisory_model_bridge import process_advisory_model
    from agentic_company.db import AdvisoryModelHandoffRow
    from test_chat_dispatch import result

    child, cid, _ = admit_consultation(delegation)
    factory = delegation["factory"]
    engines = []

    def role(name, user):
        url = os.getenv("AGENTIC_COMPANY_TEST_DB_" + name + "_URL")
        if url:
            engine, sessions = make_session_factory(url, expected_role=user)
            engines.append(engine)
            return sessions
        return factory

    advisory = role("ADVISORY", "agentic_company_advisory_worker")
    model = role("MODEL", "agentic_company_model_worker")
    sent = []

    def withdraw():
        with factory.begin() as s:
            s.get(MissionTaskRow, child["id"]).version += 1

    def send(_url, _key, payload, *, timeout_seconds):
        assert delegation["content"] in payload["messages"][-1]["content"]
        sent.append(True)
        if change == "after-send":
            withdraw()
        answer = result(payload["model"], input_tokens=145, output_tokens=25)
        answer["choices"][0]["message"]["content"] = json.dumps(
            {"answer": "A parent synthesis from the reviewed document.", "uncertainty": ""}
        )
        return answer

    wait = collaboration_worker._wait_for_model

    def handoff(*args):
        if change == "before-reservation":
            withdraw()
        process_advisory_model(model, send=send)
        return wait(*args)

    monkeypatch.setattr(collaboration_worker, "_wait_for_model", handoff)
    try:
        assert process_one(advisory, "sqlite:///unused", through_model_worker=True)
        assert not process_advisory_model(model, send=send)
    finally:
        for engine in engines:
            engine.dispose()
    with factory() as s:
        bridge = s.scalar(
            select(AdvisoryModelHandoffRow).where(AdvisoryModelHandoffRow.collaboration_id == cid)
        )
        assert bridge is not None
        assert (
            bridge.state
            == {"none": "completed", "before-reservation": "blocked", "after-send": "invalid"}[
                change
            ]
        ), bridge.error_code
        assert bool(bridge.answer_json) is (change == "none")
        request = s.get(CollaborationRequestRow, cid)
        assert bool(request.response) is (change == "none")
    assert len(sent) == (0 if change == "before-reservation" else 1)




@pytest.mark.parametrize("native_task", [True], indirect=True)
def test_parent_uses_document_from_an_admitted_delegated_leaf(native_task):
    from sqlalchemy import select
    from agentic_company.chat_dispatch import dispatch_reserved_chat_run
    from agentic_company.db import TaskInteractionRow
    from agentic_company.oidc import SecuritySettings
    from test_chat_tool_dispatch import answer

    api, db, models, wid, child_url, child, docs, model_name = native_task
    _, native = start_task(api, db, wid, child_url + "/native-run", child)
    response = answer(model_name)
    outcome = dispatch_reserved_chat_run(
        models, SecuritySettings(), wid, native["run_id"], send=lambda *_args, **_kwargs: response
    )
    assert outcome.state == "completed"
    current = api.get(child_url).json()
    with db() as session:
        link = session.scalar(
            select(TaskInteractionRow).where(
                TaskInteractionRow.workspace_id == wid,
                TaskInteractionRow.child_task_id == current["id"],
            )
        )
        parent_url = child_url.rsplit("/", 1)[0] + "/" + link.task_id
        delegation_id = link.collaboration_id
    content = response["choices"][0]["message"]["content"]
    flow = {
        "client": api,
        "documents": docs,
        "parent_url": parent_url,
        "child": current,
        "turn_id": native["turn_id"],
        "content": content,
        "collaboration": delegation_id,
    }
    _, cid, receipt = admit_consultation(flow)
    engine = None
    worker = db
    pg = os.getenv("AGENTIC_COMPANY_TEST_DB_ADVISORY_URL")
    if pg:
        engine, worker = make_session_factory(pg, expected_role="agentic_company_advisory_worker")
    observed = []

    def adviser(rid, context):
        assert rid == cid
        observed.append(context["delegated_return"])
        return {"answer": "Parent read the admitted leaf document.", "uncertainty": ""}

    try:
        assert process_one(worker, "sqlite:///unused", adviser=adviser)
    finally:
        if engine:
            engine.dispose()
    assert observed == [
        {
            "child_task_id": current["id"],
            "receipt_sha256": receipt["receipt_sha256"],
            "answer": content,
        }
    ]
