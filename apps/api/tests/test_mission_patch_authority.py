"""One-file patch authority follows the reviewed Mission contract generation."""
from uuid import uuid4

import pytest

from agentic_company.patch_model_worker import process_one as draft_patch
from agentic_company.patch_snapshot_worker import process_one as snapshot_file
from test_delivery import setup_execution
from test_mission_tasks import new
from test_native_task_text_delivery import checked
from test_patch_proposals import payload, valid_suggestion


def approve_revision(api, mission, task, number, parent=None):
    contracts = mission + "/contracts"
    goal = checked(api.get(mission), 200)["objective"]
    change = {"request_id": str(uuid4()), "expected_revision": number - 1, "parent_revision": parent,
              "source_plan_sha256": task["plan_sha256"], "change_summary": "Review the proposed file scope.",
              "contract": {"original_request": goal, "objective": goal,
                  "requirements": [{"id": "REQ-FILE", "statement": f"Apply document revision {number} only."}],
                  "criteria": [{"id": "CRIT-FILE", "requirement_id": "REQ-FILE", "check_id": "CHECK-FILE",
                                "description": "Review the exact documentation change.", "evidence_class": "artifact"}]}}
    draft = checked(api.post(contracts, json=change), 201)
    pin = {"expected_contract_sha256": draft["contract_sha256"]}
    coverage = [{"target_kind": kind, "target_id": target, "task_ids": [task["id"]], "check_ids": ["CHECK-FILE"]}
                for kind, target in (("requirement", "REQ-FILE"), ("criterion", "CRIT-FILE"))]
    checked(api.post(f"{contracts}/{number}/coverage", json={**pin, "items": coverage}), 200)
    checked(api.post(f"{contracts}/{number}/approve", json=pin), 200)
    return draft["contract_sha256"]


@pytest.mark.parametrize("phase", ["before_send", "before_accept"])
def test_direct_patch_cannot_cross_a_contract_change(tmp_path, phase):
    api, engine, factory, root, base, mid, tree, _ = setup_execution(tmp_path)
    try:
        mission = f"{base}/{mid}"
        checked(api.post(mission + "/approve"), 200)
        task = new(api, mission + "/tasks", "review-file")
        first = approve_revision(api, mission, task, 1)
        target = mission + "/patch-draft"
        checked(api.post(target, json={**payload(tree), "expected_contract_sha256": first}), 202)
        assert snapshot_file(factory, root)
        if phase == "before_accept":
            assert draft_patch(factory, "sqlite:///unused", suggest=valid_suggestion)
            proposal = checked(api.get(target), 200)
        approve_revision(api, mission, task, 2, 1)
        if phase == "before_send":
            sends = []
            def record_send(*args):
                sends.append(1)
                return valid_suggestion(*args)
            draft_patch(factory, "sqlite:///unused", suggest=record_send)
            assert sends == []
        else:
            result = api.post(target + "/accept", json={"proposal_id": proposal["id"],
                "expected_proposal_sha256": proposal["proposed_sha256"], "confirm": True})
            assert result.status_code == 409, result.text
    finally:
        api.__exit__(None, None, None)
        engine.dispose()
