# Native Task wave admission

A Workspace editor can confirm one or two independently quoted Tasks in one transaction at `POST /api/workspaces/{wid}/missions/{mid}/tasks/native-wave`. Use the existing Task-native quote for each Task under the same signed identity. Submit a `tasks` array with one `task_id` and its full `confirmation` object per entry. The confirmation follows the existing single-Task request, including exact Task version, quote digest, cost, currency, explicit provider consent and a distinct request ID.

The server orders Tasks by ID and uses the existing workspace budget and Mission graph locks. Each new root or continuation occupies one slot until its reservation settles; an unknown outcome retains its reservation. The two-slot Mission ceiling applies to all new native Task admissions, including individual requests. Previously admitted work retains its existing allowance. General conversation Runs and advisory dispatch use their existing capacity rules.

A stale confirmation, exhausted budget or missing permission rolls back the entire set. Resubmitting only exact prior confirmations returns the original per-Task receipts, even at capacity. Combining existing and new confirmations in one wave is rejected. No separate batch ID is needed. The response exposes `mode`, `replayed` and `admissions` sorted by Task ID. Each Run uses the same durable worker, current authority fences, settlement and document lifecycle as its individually confirmed counterpart.

The current native profile supports assigned non-Project leaves, including a valid single-hop delegated leaf. Tasks with prerequisites remain withheld. Input resolution and continuation require their existing individual requests. No background successor selection, automatic rework, typed prerequisite consumption or shared resource arbitration is introduced by this API. These remain open DEL-04 requirements. No migration or database grant change is required.

## Validation

At `15a19a9503dda1dc518cf21ef52688e453b83867` the local database passed 30 checks, including original single-Task, continuation, direct delivery and route-identity regressions. Restricted PostgreSQL passed 10 Task admission and wave checks. At `b609882fb1d7684557d158fe67fe59c970833ab2` both databases passed the extended signed-client case that lowers the Workspace limit to fund only the first leaf, verifies complete rollback, then restores the budget and dispatches both leaves. The same case exercises exact replay, foreign actor rejection, single-entry and wave capacity, retained unknown reservations, revocation before send and reuse after a known unsent settlement. The model worker used an injected provider call. The OIDC fixture used signed tokens and a local test issuer. See [the full selectors and counts](../acceptance/assets/native-waves-20261214/checks.json).

After integrating #169, at `938b1fc2f07b1d1694a8ef0ba2567df24a0e7e33` the [SQLite run](../acceptance/assets/native-waves-20261214/sqlite.json) passed 25 tests and skipped one PostgreSQL-role check. [Restricted PostgreSQL](../acceptance/assets/native-waves-20261214/restricted_postgres.json) passed all 19 selected cases, including that role check. Neither run reported a failure or error. The post-integration tests included source withdrawal before first send and publication under the native worker authorization boundary.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
cases="apps/api/tests/test_task_native_wave.py apps/api/tests/test_task_native_execution.py apps/api/tests/test_contract_drift.py"
python -m pytest -q $cases apps/api/tests/test_native_continuations.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/waves.xml $cases
```
