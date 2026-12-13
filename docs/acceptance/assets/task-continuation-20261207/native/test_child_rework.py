"""Rework a completed continuation and reject stale delegated authority."""
import pytest

from agentic_company.db import MissionTaskRow, ModelBudgetRow
from agentic_company.task_native_models import TaskNativeAdmissionRow
from test_chat_tool_dispatch import answer
from test_model_connections import master_key  # noqa: F401
from test_same_attempt import confirmation, dispatch, prepare, response
from test_task_native_execution import native_task, rework_body, start_task  # noqa: F401


def paused_quote(fixture):
    api = fixture[0]
    path, _, root, pause, resume = prepare(fixture)
    response(api.post(path + "/pause", json=pause), 200)
    quote = response(api.post(path + "/quote", json=resume), 200)
    return path, root, confirmation(resume, quote)


def test_completed_child_rework_uses_exact_run(native_task):
    api, factory, _, wid, task_url, _, _, model = native_task
    path, root, body = paused_quote(native_task)
    child = response(api.post(path, json=body), 202)
    assert dispatch(native_task, child["run_id"], lambda *_a, **_kw: answer(model)).state == "completed"
    task = response(api.get(task_url), 200)
    assert api.post(path + "/rework", json=rework_body(task, root["run_id"])).status_code == 409
    request = rework_body(task, child["run_id"])
    revised = response(api.post(path + "/rework", json=request), 200)
    assert revised["state"] == "needs_changes"
    assert api.post(path + "/rework", json=request).status_code == 409
    fresh_task = response(api.get(task_url), 200)
    _, fresh = start_task(api, factory, wid, path, fresh_task, prior_admissions=1)
    assert fresh["task_attempt"] == root["task_attempt"] + 1
    assert fresh["turn_id"] != root["turn_id"]


@pytest.mark.parametrize("native_task", [True], indirect=True)
def test_delegation_parent_change_invalidates_child_confirmation(native_task):
    api, factory, _, wid, _, _, _, _ = native_task
    path, root, body = paused_quote(native_task)
    with factory.begin() as s:
        admission = s.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid, run_id=root["run_id"]).one()
        parent = s.get(MissionTaskRow, admission.parent_task_id)
        parent.version += 1
    assert api.post(path, json=body).status_code == 409
    current = response(api.get(path), 200)
    assert current["run_id"] == root["run_id"] and current["state"] == "paused"
    with factory() as s:
        assert s.get(ModelBudgetRow, wid).reserved_microusd == 0
