# Native Task contract drift validation

Tested source `3c4fc9f32a9f7d3dce9e7f3d44d01ba75aa58461`. The two independent database runs used the same four selectors. The fixture used a controlled provider. SQLite passed 23 and skipped the restricted-role predicate test. Restricted PostgreSQL passed all 24 after upgrading an empty database through migration 0145 and provisioning service roles. [Case results](results.json) record each outcome.

At baseline `aca8ed9550636f12512473509ec49723809aafe1`, apply the first regression selector from this revision, admit a Task with a declared artifact input, delete the artifact, and dispatch the admitted Run. Both database runs observed one provider invocation and a completed Run. The expected result is zero calls, a persisted blocker, and a released reservation. The changed implementation also checks source replacement during provider execution and access to a previously delivered output after withdrawal.

The concurrent contract test submits different changes against the same parent revision. Exactly one persists. Approval binds the next Task revision, invalidates the first admission quote, and cannot change an active Task's binding. The worker-role test verifies that another Workspace or Run does not match the predicate and that the role has no direct read privilege for source bytes or the full contract.

For the repository test environment with PostgreSQL 17 tools installed, run from the root using Bash:

```bash
export PYTHONPATH=apps/api:scripts:apps/api/tests
cases=(
  apps/api/tests/test_contract_drift.py
  apps/api/tests/test_task_native_execution.py
  docs/acceptance/assets/task-continuation-20261207/native/test_same_attempt.py::test_stale_confirmation_never_relinks
  apps/api/tests/test_mission_contract_clarification.py
)
python -m pytest -q --tb=short --junitxml=/tmp/contract-drift-sqlite.xml "${cases[@]}"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/contract-drift-pg.xml "${cases[@]}"
```

A-05 remains open. On PostgreSQL a document-backed declared input has an explicit admission blocker because the restricted worker cannot independently reauthorize its upstream document ancestry. Separate evidence is required for reauthorizing this class of source and for the complete contract drift acceptance gates.
