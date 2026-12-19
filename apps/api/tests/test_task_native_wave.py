"""Authenticated native leaves use one atomic admission and stable per-Task receipts."""
from uuid import uuid4

import pytest

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import MissionRow, ModelBudgetRow
from agentic_company.oidc import SecuritySettings
from agentic_company.provider_egress import ProviderEgressError
from test_chat_tool_dispatch import answer
from agentic_company.task_native_models import TaskNativeAdmissionRow
from test_model_connections import master_key  # noqa: F401
from test_native_task_text_delivery import checked
from test_security import secured_client, signing_key, grant  # noqa: F401
from test_task_dispatcher import dispatch_payload
from test_task_document_returns import attachment, review
from test_task_native_execution import native_task  # noqa: F401
from test_workspace_invitations import parallel


@pytest.mark.parametrize("native_task", ["native-wave"], indirect=True)
def test_oidc_wave_atomic_bound_and_revocation(native_task, signing_key, monkeypatch):
    local, factory, worker, wid, task_url, _, _, model = native_task
    tasks = task_url.rsplit("/", 1)[0]
    endpoint = tasks + "/native-wave"
    leaves = {row["task_key"]: row for row in checked(local.get(tasks), 200)}
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with secured_client(factory.kw["bind"].url.render_as_string(hide_password=False), signing_key) as (api, app, token, _):
        grant(api, token, wid, "wave-editor", "editor")
        grant(api, token, wid, "wave-reader", "viewer")
        headers = {"Authorization": "Bearer " + token("wave-editor")}

        def confirmation(key):
            row = leaves[key]
            url = f"{tasks}/{row['id']}/native-run"
            request = {"expected_task_version": row["version"], "output_tokens": 128}
            quote = checked(api.post(url + "/quote", headers=headers, json=request), 200)
            return {"task_id": row["id"], "confirmation": {**request, "request_id": str(uuid4()),
                    "expected_quote_sha256": quote["quote_sha256"], "budget_unit": quote["budget_unit"],
                    "confirm_reservation_amount": quote["reservation_amount"], "confirm_provider_send": True}}

        first = confirmation("native-execution")
        budget_url = f"/api/workspaces/{wid}/model-connections/budget-policy/current"
        admin = {"Authorization": "Bearer " + token()}
        budget = checked(api.get(budget_url, headers=admin), 200)
        limited = checked(api.put(budget_url, headers=admin, json={
            "expected_version": budget["version"], "limit_microusd": first["confirmation"]["confirm_reservation_amount"]}), 200)
        budget_entries = [confirmation("native-execution"), confirmation("second-leaf")]
        insufficient = api.post(endpoint, json={"tasks": budget_entries}, headers=headers)
        assert insufficient.status_code == 409 and "BUDGET" in insufficient.text
        with factory() as session:
            assert session.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid).count() == 0
            assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
        checked(api.put(budget_url, headers=admin, json={
            "expected_version": limited["version"], "limit_microusd": budget["limit_microusd"]}), 200)
        first, second, third = [confirmation(key) for key in ("native-execution", "second-leaf", "third-leaf")]
        selected = sorted((first, second), key=lambda item: item["task_id"])
        request = {"tasks": selected}
        assert api.post(endpoint, json=request).status_code == 401
        assert api.post(endpoint, json=request, headers={"Authorization": "Bearer " + token("wave-reader")}).status_code == 403
        assert api.post(endpoint, json={"tasks": [first, first]}, headers=headers).status_code == 422
        duplicate_key = {**second, "confirmation": {**second["confirmation"],
                         "request_id": first["confirmation"]["request_id"]}}
        assert api.post(endpoint, json={"tasks": [first, duplicate_key]}, headers=headers).status_code == 422
        assert api.post(endpoint, json={"tasks": [first, second, third]}, headers=headers).status_code == 422
        stale = {**selected[1], "confirmation": {**selected[1]["confirmation"], "expected_quote_sha256": "0"*64}}
        assert api.post(endpoint, headers=headers, json={"tasks": [selected[0], stale]}).status_code == 409
        with factory() as session:
            assert session.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid).count() == 0
            assert session.get(ModelBudgetRow, wid).reserved_microusd == 0
        dependent = leaves["dependent-report"]
        denied = api.post(f"{tasks}/{dependent['id']}/native-run/quote", headers=headers,
                          json={"expected_task_version": dependent["version"], "output_tokens": 128})
        assert denied.status_code == 409
        def submit():
            return api.post(endpoint, json=request, headers=headers)
        replies = parallel(submit, submit)
        assert any(row.status_code == 202 for row in replies), [row.text for row in replies]
        assert all(row.status_code in {202, 409} for row in replies)
        saved = checked(submit(), 202)
        assert saved["replayed"] and {row["task_id"] for row in saved["admissions"]} == {first["task_id"], second["task_id"]}
        grant(api, token, wid, "another-editor", "editor")
        assert api.post(endpoint, json=request, headers={"Authorization": "Bearer " + token("another-editor")}).status_code == 409
        changed = {**selected[1], "confirmation": {**selected[1]["confirmation"], "output_tokens": 64}}
        assert api.post(endpoint, json={"tasks": [selected[0], changed]}, headers=headers).status_code == 409
        assert api.post(endpoint, json={"tasks": [first, third]}, headers=headers).status_code == 409
        outside = api.post(f"{tasks}/{third['task_id']}/native-run", json=third["confirmation"], headers=headers)
        assert outside.status_code == 409 and "capacity" in outside.text
        cross_mode = api.post(f"{tasks}/{third['task_id']}/dispatch", headers=headers,
                              json=dispatch_payload(leaves["third-leaf"]["version"]))
        assert cross_mode.status_code == 409 and "capacity" in cross_mode.text, cross_mode.text
        with factory() as session:
            assert session.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid).count() == 2
            assert session.get(ModelBudgetRow, wid).reserved_microusd == sum(
                row["confirmation"]["confirm_reservation_amount"] for row in selected)
        settings = app.state.security.settings
        unknown, untouched = saved["admissions"]
        sends = []

        def timeout(*args, **kwargs):
            sends.append(True)
            raise ProviderEgressError("PROVIDER_TIMEOUT", outcome_unknown=True)

        assert dispatch_reserved_chat_run(worker, settings, wid, unknown["run_id"], send=timeout).state == "unknown"
        assert dispatch_reserved_chat_run(worker, settings, wid, unknown["run_id"], send=timeout).state == "not_claimed"
        assert len(sends) == 1
        assert api.post(endpoint, json={"tasks": [third]}, headers=headers).status_code == 409
        grant(api, token, wid, "wave-editor", "viewer")
        assert submit().status_code == 403
        outcome = dispatch_reserved_chat_run(worker, settings, wid, untouched["run_id"],
            send=lambda *args, **kwargs: pytest.fail("A revoked editor must not dispatch"))
        assert outcome.state == "blocked"
        grant(api, token, wid, "wave-editor", "editor")
        replacement = checked(api.post(endpoint, json={"tasks": [third]}, headers=headers), 202)["admissions"][0]
        outcome = dispatch_reserved_chat_run(worker, settings, wid, replacement["run_id"],
                                             send=lambda *_args, **_kwargs: answer(model))
        assert outcome.state == "completed", outcome
        with factory() as session:
            assert session.get(ModelBudgetRow, wid).reserved_microusd == unknown["reservation_amount"]


def confirm_leaf(api, tasks, first, row):
    path = f"{tasks}/{row['id']}"
    if not row["owner_agent_id"]:
        row = checked(api.post(path + "/assign", json={"expected_version": row["version"],
                      "agent_id": first["owner_agent_id"]}), 200)
    request = {"expected_task_version": row["version"], "output_tokens": 128}
    quote = checked(api.post(path + "/native-run/quote", json=request), 200)
    return {"task_id": row["id"], "confirmation": {
        **request, "request_id": str(uuid4()), "expected_quote_sha256": quote["quote_sha256"],
        "budget_unit": quote["budget_unit"], "confirm_reservation_amount": quote["reservation_amount"],
        "confirm_provider_send": True}}


@pytest.mark.parametrize("native_task", ["output-claims"], indirect=True)
@pytest.mark.parametrize("unknown", [False, True])
def test_exclusive_outputs_follow_unsettled_native_generations(native_task, unknown):
    api, db, workers, wid, url, first, _, model = native_task
    tasks = url.rsplit("/", 1)[0]
    endpoint = tasks + "/native-wave"
    leaves = {row["task_key"]: row for row in checked(api.get(tasks), 200)}

    a, b, separate = [confirm_leaf(api, tasks, first, leaves[key])
                      for key in ("native-execution", "second-leaf", "third-leaf")]
    # A still-current quote cannot override a paused Mission.
    mid = tasks.split("/")[-2]
    with db.begin() as session:
        mission = session.get(MissionRow, mid)
        previous = mission.state
        mission.state = "paused"
    assert api.post(endpoint, json={"tasks": [a]}).status_code == 409
    with db.begin() as session:
        session.get(MissionRow, mid).state = previous
    denied = api.post(endpoint, json={"tasks": [a, b]})
    assert denied.status_code == 409 and "output already claimed" in denied.text, denied.text
    with db() as session:
        assert session.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid).count() == 0
        assert session.get(ModelBudgetRow, wid).reserved_microusd == 0

    def submit(item):
        return api.post(f"{tasks}/{item['task_id']}/native-run", json=item["confirmation"])

    replies = parallel(lambda: submit(a), lambda: submit(b))
    assert sorted(reply.status_code for reply in replies) == [202, 409], [r.text for r in replies]
    winner = next(reply.json() for reply in replies if reply.status_code == 202)
    current, waiting = (a, b) if a["task_id"] == winner["task_id"] else (b, a)
    assert checked(submit(current), 202)["run_id"] == winner["run_id"]
    assert submit(waiting).status_code == 409
    # The independent output can run alongside the holder.
    independent = checked(submit(separate), 202)

    def send(*args, **kwargs):
        if unknown:
            raise ProviderEgressError("PROVIDER_TIMEOUT", outcome_unknown=True)
        return answer(model)

    for run, sender, expected in [(independent, lambda *a, **k: answer(model), "completed"),
                                   (winner, send, "unknown" if unknown else "completed")]:
        result = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, run["run_id"], send=sender)
        assert result.state == expected, result
    # No capacity pressure remains. Only an unresolved writer may block the next generation.
    retry = submit(waiting)
    if unknown:
        assert retry.status_code == 409 and "output already claimed" in retry.text, retry.text
    else:
        successor = checked(retry, 202)
        assert successor["run_id"] != winner["run_id"]
    late = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, winner["run_id"],
                                     send=lambda *a, **k: pytest.fail("A previous generation cannot resend"))
    assert late.state == "not_claimed"


@pytest.mark.parametrize("native_task", ["output-claims"], indirect=True)
def test_successor_waits_for_both_reviewed_wave_inputs(native_task):
    api, db, workers, wid, url, first, docs, model = native_task
    tasks = url.rsplit("/", 1)[0]
    endpoint = tasks + "/native-wave"
    leaves = {row["task_key"]: row for row in checked(api.get(tasks), 200)}
    target = leaves["final-report"]
    path = f"{tasks}/{target['id']}"
    target = checked(api.post(path + "/assign", json={"expected_version": target["version"],
                          "agent_id": first["owner_agent_id"]}), 200)
    quote = {"expected_task_version": target["version"], "output_tokens": 128}
    confirmed = [confirm_leaf(api, tasks, first, leaves[key]) for key in ("native-execution", "third-leaf")]
    wave = checked(api.post(endpoint, json={"tasks": confirmed}), 202)
    replies = ["Twenty observations from the reviewed report.", "Seven figures from the verified dataset."]
    assert len(wave["admissions"]) == 2
    for run, content in zip(wave["admissions"], replies, strict=True):
        response = answer(model)
        response["choices"][0]["message"]["content"] = content
        outcome = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, run["run_id"],
                                              send=lambda *a, **k: response)
        assert outcome.state == "completed", outcome
        child = checked(api.get(f"{tasks}/{run['task_id']}"), 200)
        doc = checked(api.post(docs, json=attachment({"child": child, "turn_id": run["turn_id"],
                                                     "content": content})), 201)
        assert api.post(path + "/native-run/quote", json=quote).status_code == 409
        checked(review(api, docs, doc), 201)
    payload = {"tasks": [confirm_leaf(api, tasks, first, target)]}
    successor = checked(api.post(endpoint, json=payload), 202)["admissions"][0]
    replay = checked(api.post(endpoint, json=payload), 202)
    assert replay["replayed"] and replay["admissions"][0]["run_id"] == successor["run_id"]

    def synthesize(url, credential, body, **kwargs):
        for content in replies:
            assert any(content in part.get("content", "") for part in body["messages"])
        return answer(model)

    outcome = dispatch_reserved_chat_run(workers, SecuritySettings(), wid, successor["run_id"], send=synthesize)
    assert outcome.state == "completed", outcome
    with db() as session:
        assert session.query(TaskNativeAdmissionRow).filter_by(workspace_id=wid).count() == 3
