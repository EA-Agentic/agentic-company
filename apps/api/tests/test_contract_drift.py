"""Contract source withdrawal fences a pending Task Run before provider dispatch."""

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import ModelBudgetRow, ModelRunCallRow
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_task_native_execution import native_task, start_task  # noqa: F401


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
def test_withdrawn_contract_input_blocks_admitted_task_dispatch(native_task):
    api, db, worker, wid, task_url, task, _, model = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    revision = api.get(contracts).json()["items"][0]
    path = task_url + "/native-run"
    _, admission = start_task(api, db, wid, path, task)
    reference = revision["contract"]["source_refs"][0]
    assert api.delete(f"/api/workspaces/{wid}/artifacts/{reference['object_id']}").status_code == 204
    sends = []

    def provider(*args, **kwargs):
        sends.append(True)
        return answer(model)

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, admission["run_id"], send=provider)
    assert (outcome.state, sends) == ("blocked", [])
    with db() as session:
        assert session.query(ModelRunCallRow).filter_by(run_id=admission["run_id"]).count() == 0
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0


@pytest.mark.parametrize(
    "damage", ["none", "skill-deactivated", "knowledge-replaced", "after-send", "after-delivery"]
)
@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
def test_dispatch_and_delivery_follow_exact_source_inventory(native_task, damage):
    from hashlib import sha256
    from uuid import uuid4

    from test_knowledge_sources import source
    from test_skills import activate, evaluate, propose
    from test_task_document_returns import attachment

    api, db, worker, wid, task_url, _, documents, model = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    first = api.get(contracts).json()["items"][0]
    content = "Verified catalog content."
    knowledge_url = f"/api/workspaces/{wid}/knowledge/sources"
    knowledge = api.post(knowledge_url, json=source("Catalog reference", content, "workspace"))
    assert knowledge.status_code == 201, knowledge.text
    knowledge_id = knowledge.json()["id"]
    skills = f"/api/workspaces/{wid}/skills"
    skill = propose(api, skills).json()
    assert evaluate(api, skills, skill).status_code == 200
    assert activate(api, skills, skill).status_code == 200
    refs = [
        *first["contract"]["source_refs"],
        {
            "kind": "knowledge",
            "object_id": knowledge_id,
            "revision": "1",
            "sha256": sha256(content.encode()).hexdigest(),
        },
        {
            "kind": "skill",
            "object_id": skill["slug"],
            "revision": skill["id"],
            "sha256": skill["content_sha256"],
        },
    ]
    change = {
        "request_id": str(uuid4()),
        "expected_revision": 1,
        "parent_revision": 1,
        "source_plan_sha256": first["source_plan_sha256"],
        "change_summary": "Review the additional catalog sources.",
        "contract": {**first["contract"], "source_refs": refs},
    }
    changed = api.post(contracts, json=change)
    assert changed.status_code == 201, changed.text
    pin = {"expected_contract_sha256": changed.json()["contract_sha256"]}
    assert api.post(contracts + "/2/coverage", json={**pin, "items": first["coverage"]}).status_code == 200
    pin["expected_coverage_sha256"] = first["coverage_sha256"]
    assert api.post(contracts + "/2/approve", json=pin).status_code == 200
    path = task_url + "/native-run"
    _, admission = start_task(api, db, wid, path, api.get(task_url).json())
    if damage == "skill-deactivated":
        result = api.post(
            skills + "/" + skill["slug"] + "/deactivate", json={"expected_generation": 1, "confirm": True}
        )
        assert result.status_code == 200, result.text
    if damage == "knowledge-replaced":
        result = api.post(
            knowledge_url + "/" + knowledge_id + "/revisions",
            json={"request_id": str(uuid4()), "expected_version": 1, "content": "Updated catalog content."},
        )
        assert result.status_code == 201, result.text
    artifact_url = f"/api/workspaces/{wid}/artifacts/{refs[0]['object_id']}"
    sends = []

    def provider(*args, **kwargs):
        sends.append(True)
        if damage == "after-send":
            assert api.delete(artifact_url).status_code == 204
        return answer(model)

    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, admission["run_id"], send=provider)
    status = api.get(path).json()
    if damage in {"skill-deactivated", "knowledge-replaced"}:
        assert (outcome.state, sends) == ("blocked", [])
    else:
        assert (outcome.state, sends) == ("completed", [True])
    assert status["settlement_state"] == "settled"
    if damage == "after-send":
        assert status["response_sha256"] is None and status["blocker"] == "TASK_NATIVE_CHANGED"
    elif damage in {"none", "after-delivery"}:
        document = api.post(
            documents,
            json=attachment(
                {
                    "child": api.get(task_url).json(),
                    "turn_id": admission["turn_id"],
                    "content": answer(model)["choices"][0]["message"]["content"],
                }
            ),
        )
        assert document.status_code == 201, document.text
        target = document.json()["content_url"]
        assert api.get(target).status_code == 200
        if damage == "after-delivery":
            assert api.delete(artifact_url).status_code == 204
            assert api.get(target).status_code in {404, 409}


def test_quote_for_a_document_reference_reports_its_worker_boundary(native_task):
    from agentic_company.contract_sources import require_contract_sources, require_native_task_sources
    from agentic_company.db import MissionRow
    from agentic_company.mission_contracts import MissionContract
    from fastapi import HTTPException
    from test_task_document_returns import attachment

    api, db, worker, wid, task_url, task, documents, model = native_task
    _, admission = start_task(api, db, wid, task_url + "/native-run", task)
    output = answer(model)
    result = dispatch_reserved_chat_run(
        worker, SecuritySettings(), wid, admission["run_id"], send=lambda *a, **k: output
    )
    assert result.state == "completed"
    content = output["choices"][0]["message"]["content"]
    made = api.post(
        documents,
        json=attachment(
            {"child": api.get(task_url).json(), "turn_id": admission["turn_id"], "content": content}
        ),
    )
    assert made.status_code == 201, made.text
    document = made.json()
    original = api.get(documents.removesuffix("/documents") + "/contracts").json()["items"][0]
    contract = MissionContract.model_validate(
        {
            **original["contract"],
            "source_refs": [
                {
                    "kind": "artifact",
                    "object_id": document["artifact_id"],
                    "revision": "1",
                    "sha256": document["content_sha256"],
                }
            ],
        }
    )
    with db() as session:
        mission = session.get(MissionRow, document["mission_id"])
        require_contract_sources(session, wid, mission, contract, "local-operator", allow_private=True)
        pins = require_native_task_sources(
            session, wid, mission, contract, "local-operator", allow_private=True
        )
        if session.get_bind().dialect.name == "postgresql":
            assert set(pins) == {document["id"]}
            from agentic_company.db import AgentProfileRow

            agent = session.get(AgentProfileRow, task["owner_agent_id"])
            agent.skill_ids_json = '["fixture-unselected-guidance"]'
            session.flush()
            with pytest.raises(HTTPException, match="restricted Task worker cannot reauthorize"):
                require_native_task_sources(
                    session, wid, mission, contract, "local-operator", allow_private=True
                )


def test_restricted_source_predicate_only_reveals_exact_run_eligibility(native_task):
    import os
    from uuid import uuid4

    from sqlalchemy import create_engine, text

    if not os.getenv("AGENTIC_COMPANY_TEST_DB_MODEL_URL"):
        pytest.skip("Restricted PostgreSQL login required")
    api, db, worker, wid, task_url, task, _, model = native_task
    _, admission = start_task(api, db, wid, task_url + "/native-run", task)
    query = text("SELECT public.agentic_company_native_sources_current(:wid,:rid)")
    with worker() as session:
        assert session.scalar(query, {"wid": wid, "rid": admission["run_id"]}) is True
        assert session.scalar(query, {"wid": str(uuid4()), "rid": admission["run_id"]}) is False
        assert session.scalar(query, {"wid": wid, "rid": str(uuid4())}) is False
        assert not session.scalar(
            text("SELECT has_column_privilege(current_user,'managed_artifacts','content','SELECT')")
        )
        assert not session.scalar(
            text(
                "SELECT has_column_privilege(current_user,'mission_contract_revisions','contract_json','SELECT')"
            )
        )
    for name in ("API", "INTERACTIONS", "ADVISORY"):
        url = os.environ[f"AGENTIC_COMPANY_TEST_DB_{name}_URL"]
        engine = create_engine(url)
        try:
            with engine.connect() as conn:
                assert not conn.scalar(
                    text(
                        "SELECT has_function_privilege(current_user, "
                        "'public.agentic_company_native_sources_current(text,text)','EXECUTE')"
                    )
                )
        finally:
            engine.dispose()
    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, admission["run_id"],
                                         send=lambda *args, **kwargs: answer(model))
    assert outcome.state == "completed"


def test_concurrent_contract_change_and_stale_admission_cannot_expand_active_scope(native_task):
    from uuid import uuid4

    from test_workspace_invitations import parallel

    api, db, worker, wid, task_url, task, _, model = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    first = api.get(contracts).json()["items"][0]
    quote_request = {"expected_task_version": task["version"], "output_tokens": 128}
    path = task_url + "/native-run"
    quote = api.post(path + "/quote", json=quote_request).json()
    stale_confirmation = {
        **quote_request,
        "request_id": str(uuid4()),
        "expected_quote_sha256": quote["quote_sha256"],
        "confirm_reservation_amount": quote["reservation_amount"],
        "budget_unit": quote["budget_unit"],
        "confirm_provider_send": True,
    }
    change = {
        "request_id": str(uuid4()),
        "expected_revision": 1,
        "parent_revision": 1,
        "source_plan_sha256": first["source_plan_sha256"],
        "change_summary": "Review narrower delivery constraints.",
        "contract": {**first["contract"], "constraints": ["Use the reviewed local sources only."]},
    }
    before = api.get(task_url).json()
    competing = {
        **change,
        "request_id": str(uuid4()),
        "change_summary": "Review an alternate delivery constraint.",
        "contract": {**first["contract"], "constraints": ["Use the alternate reviewed sources."]},
    }
    responses = parallel(
        lambda: api.post(contracts, json=change), lambda: api.post(contracts, json=competing)
    )
    assert sorted(result.status_code for result in responses) == [201, 409]
    saved = next(result.json() for result in responses if result.status_code == 201)
    pin = {"expected_contract_sha256": saved["contract_sha256"]}
    assert api.get(task_url).json() == before
    assert api.post(contracts + "/2/coverage", json={**pin, "items": first["coverage"]}).status_code == 200
    pin["expected_coverage_sha256"] = first["coverage_sha256"]
    assert api.post(contracts + "/2/approve", json=pin).status_code == 200
    assert api.post(path, json=stale_confirmation).status_code == 409
    updated = api.get(task_url).json()
    assert updated["contract_revision"] == 2 and updated["contract_sha256"] == saved["contract_sha256"]
    _, run = start_task(api, db, wid, path, updated)
    active = api.get(task_url).json()
    assert active["state"] == "active"
    further = {
        **change,
        "request_id": str(uuid4()),
        "expected_revision": 2,
        "parent_revision": 2,
        "contract": {**first["contract"], "constraints": ["Allow a different output boundary."]},
    }
    pending = api.post(contracts, json=further)
    assert pending.status_code == 201, pending.text
    final_pin = {"expected_contract_sha256": pending.json()["contract_sha256"]}
    assert (
        api.post(contracts + "/3/coverage", json={**final_pin, "items": first["coverage"]}).status_code == 200
    )
    final_pin["expected_coverage_sha256"] = first["coverage_sha256"]
    assert api.post(contracts + "/3/approve", json=final_pin).status_code == 409
    assert api.get(task_url).json() == active
    snapshots = api.get(contracts).json()["items"]
    assert [r["state"] for r in snapshots] == ["superseded", "approved", "draft"]
    assert run["run_id"] == api.get(path).json()["run_id"]
    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run["run_id"],
                                         send=lambda *args, **kwargs: answer(model))
    assert outcome.state == "completed"


@pytest.mark.parametrize("native_task", ["native-wave"], indirect=True)
def test_amendment_review_pins_exact_task_mapping(native_task):
    from uuid import uuid4

    api, _, _, _, task_url, task, _, _ = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    first = api.get(contracts).json()["items"][0]
    draft = api.post(contracts, json={
        "request_id": str(uuid4()), "expected_revision": 1, "parent_revision": 1,
        "source_plan_sha256": first["source_plan_sha256"],
        "change_summary": "Limit the proposed change to one task.",
        "contract": {**first["contract"], "constraints": ["Keep the delivery offline."]},
    })
    assert draft.status_code == 201, draft.text
    pin = {"expected_contract_sha256": draft.json()["contract_sha256"]}
    narrow = [{**item, "task_ids": [task["id"]]} for item in first["coverage"]]
    endpoint = contracts + "/2/coverage"
    saved = api.post(endpoint, json={**pin, "items": narrow})
    assert saved.status_code == 200, saved.text
    reviewed = saved.json()["coverage_sha256"]
    assert api.get(contracts).json()["items"][1]["coverage_sha256"] == reviewed
    changed = api.post(endpoint, json={**pin, "items": first["coverage"]})
    assert changed.status_code == 200, changed.text
    current = changed.json()["coverage_sha256"]
    assert current != reviewed
    for stale in (pin, {**pin, "expected_coverage_sha256": reviewed}):
        result = api.post(contracts + "/2/approve", json=stale)
        assert result.status_code == 409 and "coverage changed" in result.json()["detail"], result.text
        assert api.get(task_url).json()["contract_revision"] == 1
        assert [row["state"] for row in api.get(contracts).json()["items"]] == ["approved", "draft"]
    approved = api.post(contracts + "/2/approve", json={**pin, "expected_coverage_sha256": current})
    assert approved.status_code == 200, approved.text
    assert api.get(task_url).json()["contract_revision"] == 2
