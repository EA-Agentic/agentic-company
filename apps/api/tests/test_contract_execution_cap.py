"""Approved native reservation limits remain bound to one exact revision."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import ModelBudgetRow
from agentic_company.mission_contracts import NativeTaskPolicy
from agentic_company.oidc import SecuritySettings
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_task_native_execution import native_task, start_task  # noqa: F401


@pytest.mark.parametrize("unit", ["USD", "codex_credit"])
def test_policy_is_typed_and_never_grants_tools(unit):
    data = {"budget_unit": unit, "max_reservation_millionths": 17, "tool_policy": "disabled"}
    policy = NativeTaskPolicy.model_validate(data)
    policy.require_quote(SimpleNamespace(currency=unit, reservation_amount=17))
    for other in ({"currency": unit, "reservation_amount": 18},
                  {"currency": "USD" if unit == "codex_credit" else "codex_credit", "reservation_amount": 1}):
        with pytest.raises(HTTPException) as exc:
            policy.require_quote(SimpleNamespace(**other))
        assert exc.value.status_code == 409
    for changes in ({"tool_policy": "all"}, {"tool_grant": "all"}, {"max_reservation_millionths": True},
                    {"max_reservation_millionths": -1}, {"max_reservation_millionths": "17"}):
        with pytest.raises(ValidationError):
            NativeTaskPolicy.model_validate({**data, **changes})


def test_change_budget_limit_requires_new_exact_approved_revision(native_task):
    api, db, worker, wid, task_url, task, _, model = native_task
    contracts = task_url.rsplit("/tasks/", 1)[0] + "/contracts"
    path = task_url + "/native-run"
    base = api.get(contracts).json()["items"][0]
    assert "native_task_policy" not in base["contract"]
    def quote():
        return api.post(path + "/quote", json={"expected_task_version": api.get(task_url).json()["version"],
                                               "output_tokens": 128})

    initial = quote().json()
    amount = initial["reservation_amount"]
    assert amount > 0
    def propose(previous, limit):
        policy = {"budget_unit": initial["budget_unit"], "max_reservation_millionths": limit, "tool_policy": "disabled"}
        res = api.post(contracts, json={"request_id": str(uuid4()), "expected_revision": previous,
            "parent_revision": previous, "source_plan_sha256": base["source_plan_sha256"],
            "change_summary": "Review the per-reservation execution cap.",
            "contract": {**base["contract"], "native_task_policy": policy}})
        assert res.status_code == 201, res.text
        pin = {"expected_contract_sha256": res.json()["contract_sha256"]}
        assert api.post(f"{contracts}/{previous+1}/coverage", json={**pin, "items": base["coverage"]}).status_code == 200
        return pin

    narrow = propose(1, amount-1)
    assert quote().json()["quote_sha256"] == initial["quote_sha256"]
    assert api.post(contracts + "/2/approve", json=narrow).status_code == 200
    rejected = quote()
    assert rejected.status_code == 409 and "approved reservation policy" in rejected.text
    wider = propose(2, amount)
    assert quote().status_code == 409
    with db() as session:
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
    assert api.post(contracts + "/3/approve", json=wider).status_code == 200
    final, run = start_task(api, db, wid, path, api.get(task_url).json())
    assert final["reservation_amount"] == amount and final["contract_sha256"] == wider["expected_contract_sha256"]
    outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run["run_id"], send=lambda *a, **k: answer(model))
    assert outcome.state == "completed" and api.get(path).json()["settlement_state"] == "settled"
