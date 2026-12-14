"""A new Mission can declare the exact output from a separate Task."""

from hashlib import sha256
from uuid import uuid4

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import MissionRow, ModelBudgetRow, NativeDecisionRow
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_mission_tasks import approve, new
from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment
from test_task_native_execution import native_task, start_task  # noqa: F401


def consumer_task(api, db, wid, source_task, original, reference):
    missions = f"/api/workspaces/{wid}/missions"
    objective = "Review the authorized published Task result."
    result = api.post(missions, json={"objective": objective})
    assert result.status_code == 201, result.text
    mid = result.json()["id"]
    with db.begin() as session:
        upstream = session.get(MissionRow, source_task["mission_id"])
        mission = session.get(MissionRow, mid)
        mission.state = "proposed"
        mission.proposal_json = upstream.proposal_json
        plan_sha = sha256(mission.proposal_json.encode()).hexdigest()
    prefix = f"{missions}/{mid}"
    approve(api, prefix + "/tasks")
    task = new(api, prefix + "/tasks", "verify-delivery", owner=source_task["owner_agent_id"])
    contract = {
        **original["contract"],
        "original_request": objective,
        "objective": objective,
        "source_refs": [reference],
    }
    draft = api.post(
        prefix + "/contracts",
        json={
            "request_id": str(uuid4()),
            "expected_revision": 0,
            "source_plan_sha256": plan_sha,
            "change_summary": "Review the exact upstream delivery.",
            "contract": contract,
        },
    )
    assert draft.status_code == 201, draft.text
    pin = {"expected_contract_sha256": draft.json()["contract_sha256"]}
    coverage = [{**item, "task_ids": [task["id"]]} for item in original["coverage"]]
    result = api.post(prefix + "/contracts/1/coverage", json={**pin, "items": coverage})
    assert result.status_code == 200, result.text
    result = api.post(prefix + "/contracts/1/approve", json=pin)
    assert result.status_code == 200, result.text
    path = prefix + "/tasks/" + task["id"]
    return path, api.get(path).json()


@pytest.mark.parametrize("native_task", ["declared-input"], indirect=True)
@pytest.mark.parametrize(
    ("origin", "damage"),
    [
        ("plain", "none"),
        ("plain", "before-send"),
        ("plain", "project-bound"),
        ("plain", "origin-removed"),
        ("private", "none"),
        ("inline", "before-send"),
        ("inline", "while-paused"),
        ("inline", "after-send"),
        ("knowledge", "none"),
        ("knowledge", "decision-integrity"),
    ],
)
def test_cross_mission_document_input_keeps_its_live_origin(native_task, origin, damage):
    api, db, worker, wid, path, task, documents, model = native_task
    _, admitted = start_task(api, db, wid, path + "/native-run", task)
    output = answer(model)
    settings = SecuritySettings()
    if origin in {"inline", "knowledge"}:
        from test_native_task_text_delivery import dispatch_final

        content = "A confirmed inventory record."
        dispatch_final(native_task, admitted, {"text_deliverable": content})
    else:
        produced = dispatch_reserved_chat_run(
            worker, settings, wid, admitted["run_id"], send=lambda *a, **k: output
        )
        assert produced.state == "completed"
        content = output["choices"][0]["message"]["content"]
    body = attachment({"child": api.get(path).json(), "turn_id": admitted["turn_id"], "content": content})
    if origin == "private":
        body.update(visibility="private", confirm_workspace_visibility=False)
    made = api.post(documents, json=body)
    assert made.status_code == 201, made.text
    doc = made.json()
    original = api.get(documents.removesuffix("/documents") + "/contracts").json()["items"][0]
    reference = {
        "kind": "artifact",
        "object_id": doc["artifact_id"],
        "revision": "1",
        "sha256": doc["content_sha256"],
    }
    if origin == "knowledge":
        imported = api.post(
            f"/api/workspaces/{wid}/knowledge/sources/from-artifact",
            json={
                "request_id": str(uuid4()),
                "artifact_id": doc["artifact_id"],
                "title": "Inventory record",
            },
        )
        assert imported.status_code == 201, imported.text
        reference.update(kind="knowledge", object_id=imported.json()["id"])
    target, target_task = consumer_task(api, db, wid, task, original, reference)
    _, run = start_task(api, db, wid, target + "/native-run", target_task, prior_admissions=1)
    if damage == "while-paused":
        from agentic_company.task_native_models import TaskNativeContinuationRow

        route = target + "/native-run"
        pause = {"expected_task_version": run["task_version"], "run_id": run["run_id"], "confirm": True}
        paused = api.post(route + "/pause", json=pause)
        assert paused.status_code == 200 and paused.json()["settlement_state"] == "settled"
        resume = {
            "expected_task_version": run["task_version"],
            "resume_from_run_id": run["run_id"],
            "output_tokens": 128,
        }
        before = api.post(route + "/quote", json=resume)
        assert before.status_code == 200, before.text
        charge = before.json()
        confirmation = {
            **resume,
            "request_id": str(uuid4()),
            "expected_quote_sha256": charge["quote_sha256"],
            "expected_resume_checkpoint_sha256": charge["resume_checkpoint_sha256"],
            "confirm_provider_send": True,
            "confirm_reservation_amount": charge["reservation_amount"],
            "budget_unit": charge["budget_unit"],
        }
        upstream = original["contract"]["source_refs"][0]["object_id"]
        assert api.delete(f"/api/workspaces/{wid}/artifacts/{upstream}").status_code == 204
        assert api.post(route + "/quote", json=resume).status_code == 409
        assert api.post(route, json=confirmation).status_code == 409
        with db() as session:
            assert session.query(TaskNativeContinuationRow).filter_by(workspace_id=wid).count() == 0
            assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
        return
    if damage == "origin-removed":
        from agentic_company.mission_delivery_models import MissionDocumentOutputRow

        with db.begin() as session:
            session.delete(session.get(MissionDocumentOutputRow, doc["id"]))
    if damage == "project-bound":
        from agentic_company.db import ProjectMissionLinkRow
        from test_project_execution import enroll

        project, _ = enroll(api, f"/api/workspaces/{wid}", "Scoped delivery")
        with db.begin() as session:
            session.add(
                ProjectMissionLinkRow(workspace_id=wid, project_id=project, mission_id=task["mission_id"])
            )
    if damage == "decision-integrity":
        with db.begin() as session:
            session.get(NativeDecisionRow, (wid, admitted["turn_id"])).decision_sha256 = "0" * 64
    if damage == "before-send":
        upstream = original["contract"]["source_refs"][0]["object_id"]
        assert api.delete(f"/api/workspaces/{wid}/artifacts/{upstream}").status_code == 204
    sends = []

    def provider(*args, **kwargs):
        sends.append(True)
        if damage == "after-send":
            upstream = original["contract"]["source_refs"][0]["object_id"]
            assert api.delete(f"/api/workspaces/{wid}/artifacts/{upstream}").status_code == 204
        return output

    result = dispatch_reserved_chat_run(worker, settings, wid, run["run_id"], send=provider)
    assert (result.state, sends) == (
        ("blocked", [])
        if damage in {"before-send", "decision-integrity", "origin-removed", "project-bound"}
        else ("completed", [True])
    )
    if damage == "after-send":
        status = api.get(target + "/native-run").json()
        assert status["blocker"] == "TASK_NATIVE_CHANGED" and status["response_sha256"] is None
    with db() as session:
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
