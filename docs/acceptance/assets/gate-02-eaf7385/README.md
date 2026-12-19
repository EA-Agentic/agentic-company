# GATE-02 exact candidate evidence

- Candidate `eaf7385d11a7bc317a6d2328cb69aecb8c5160c4` and tree `97fb10d790fdb3b4508bdd5e859addfc2745ca5e`. The user-provided baseline equals the clean candidate. No M3 changes were included. The open historical draft #117 supplies no results counted here.
- M2 remains **35/36**. All [28 direct prerequisites](prerequisites.json) have qualifying current ledger entries whose recorded commits are ancestors of the candidate. Their historical results were read and their scope checked by both plan validators.
- Python 3.12.14, Node 24.21.0, Docker Engine 28.0.4, Compose 2.34.0, Chromium 151.0.7922.34 and Playwright 1.62.0 locally. Disposable SQLite and PostgreSQL 17 used schema `0148_native_dependency_inputs` where migrated. Exact PostgreSQL roles and service/container identities are linked below.
- [Check inventory and totals](results.json) reports executions per labeled selection. Repeated, overlapping and supplemental checks are shown separately.

## Outcomes and exact selections

| Gate | Verdict | Pass | Fail | Skipped | Blocked | Not run |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| plan | PASS | 52 | 0 | 0 | 0 | 0 |
| api-unit | PASS | 17 | 0 | 0 | 0 | 0 |
| api-scope | PASS | 9 | 0 | 0 | 0 | 0 |
| postgres | PASS | 100 | 0 | 0 | 0 | 0 |
| docker | PASS | 19 | 0 | 0 | 0 | 0 |
| web | PASS | 144 | 0 | 0 | 0 | 0 |
| browser | FAIL | 279 | 2 | 0 | 0 | 1 |
| live-model | BLOCKED | 0 | 0 | 0 | 6 | 0 |

The API counts in the table are the invocation-bound native selections. Supplemental scoped integration passed 88 cases and skipped two PostgreSQL-only cases in SQLite. Both passed on restricted PostgreSQL. The full hosted and stopped duplicate local sweeps are kept separately. The Docker PASS covers the complete hosted retry plus local Workbench and role-helper checks. The browser remains failed on the original source even though the narrow correction passed on a different tree.

### Plan and local application checks

```bash
python scripts/implementation_plan.py render
git diff --exit-code
python scripts/implementation_plan.py validate
python scripts/program_plan.py validate
python scripts/program_plan.py status
python scripts/check_public_language.py
make check
python -m pytest -q scripts/tests/test_implementation_plan.py scripts/tests/test_program_plan.py
```

The plan tools validated 100 core tasks and the 171-card unified program. The focused plan suite passed 45 tests and seven subtests. The 28-case prerequisite audit read both ledgers and matched the latest qualifying receipts to each accepted commit and its ancestry.

The [native unit](unit-invocation.json) and [native scope](scope-invocation.json) runs called the repository's `scripts/pytest_evidence.py:run_pytest` from the exact checkout, with `PYTHONPATH=apps/api:apps/api/tests:scripts` and the relative selectors recorded in each receipt. The relay records actual pytest outcomes by setup, call and teardown. It retains an output digest and omits captured content. Scope coverage includes approved amendment coverage, settled Task delivery, exact bytes and immutable revision, review by a separate synthetic principal, revocation and stale access, rework admission and unknown-state no-resend.

```bash
python -m pytest -q -n 2 --junitxml=api-unit.xml apps/api/tests
python -m pytest --collect-only -q apps/api/tests
python -m pytest -q --junitxml=scripts.xml scripts/tests
python -m pytest -q --junitxml=api-scope.xml \
  apps/api/tests/test_native_scope_matrix.py apps/api/tests/test_contract_drift.py \
  apps/api/tests/test_contract_source_acceptance.py apps/api/tests/test_contract_execution_cap.py \
  apps/api/tests/test_mission_contract_approval.py apps/api/tests/test_mission_contract_clarification.py \
  apps/api/tests/test_criterion_evidence_boundary.py apps/api/tests/test_native_document_input.py \
  apps/api/tests/test_reviewed_document_source_lifecycle.py apps/api/tests/test_reviewed_document_revisions.py \
  apps/api/tests/test_document_review_races.py apps/api/tests/test_task_native_execution.py \
  apps/api/tests/test_task_document_returns.py docs/acceptance/assets/config-history-gate/test_gate.py
```

The exact-candidate [hosted API suite](https://github.com/EA-Agentic/company/actions/runs/50479321148/job/155757720126) ran 1,371 passing API cases and reported 185 skips. The duplicate broad local invocation was interrupted after 248 passes and 37 skips. Local collection found 1,556 cases, including 1,271 that did not execute in that repeat. The completed focused and hosted suites provide the reported API gate. The original local scripts run passed 320, with one optional Docker-role-file skip and 101 passing subtests. The Docker-enabled rerun for that skipped role file is recorded separately.

### PostgreSQL worker and authority checks

```bash
export PYTHONPATH=apps/api:apps/api/tests:scripts
python scripts/ci_postgres_roles.py --report postgres-roles.json
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py postgres-history.xml \
  docs/acceptance/assets/config-history-gate/test_gate.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py postgres-waves.xml \
  apps/api/tests/test_contract_drift.py apps/api/tests/test_contract_execution_cap.py \
  apps/api/tests/test_contract_source_acceptance.py apps/api/tests/test_mission_contract_clarification.py \
  apps/api/tests/test_task_packet_handoff.py apps/api/tests/test_task_native_wave.py \
  apps/api/tests/test_native_dependent_wave.py apps/api/tests/test_reviewed_dispatch_wave.py \
  apps/api/tests/test_document_review_races.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py recovery-faults.xml \
  apps/api/tests/test_native_recovery_faults.py
```

The role launcher passed two extra SQLite approval controls outside PostgreSQL totals. Its 29 PostgreSQL role and approval cases, 66 delivery cases and 2 history cases ran on role-restricted clusters. The three fault cases ran separately on an empty queue, with `agentic_company_api` and `agentic_company_model_worker`. See [role and schema receipts](postgres-roles.json).

| Forced process exit | Persisted Run | Fixture sends | Fixture settled spend | Reservation |
| --- | --- | ---: | ---: | --- |
| Claimed before request | Cancelled | 0 | 0 µUSD | Settled |
| Result received before commit | Unknown | 1 | 0 µUSD | Retained |
| Commit before return | Completed | 1 | 7 µUSD | Settled |

Recovery ran twice per case and rejected any new send. It preserved the one committed result and charge, and retained uncertain capacity. This is a deterministic provider transport with real worker exits and database transactions. A separate Docker receipt checks an interrupted effect and restored artifact identity.

### Disposable Docker boundaries

```bash
make local-init
make local-doctor
make local-up
make local-smoke
python scripts/demo_workspace.py --scenario workshop
python scripts/demo_workspace.py --scenario software
AGENTIC_COMPANY_TEST_DOCKER=1 PYTHONPATH=apps/api python -m pytest -q scripts/tests/test_local_db_role_secrets.py
python scripts/smoke_private_server.py --confirm DISPOSABLE_CI --isolated-roles --capacity \
  --report private-server-recovery.json
image=$(sed -n 's/^ARG PYTHON_IMAGE=//p' apps/api/Dockerfile)
docker build -q --target terminal -f docker/workbench/Dockerfile --build-arg BASE_IMAGE="$image" \
  -t gate-02-offline-workbench:eaf7385 .
M2_WORKBENCH_TEST_IMAGE="$(docker image inspect --format '{{.Id}}' gate-02-offline-workbench:eaf7385)" \
  python -m pytest -q apps/api/tests/test_workbench_jobs.py -k offline_transfer
```

The exact candidate's [clean Local installation](https://github.com/EA-Agentic/company/actions/runs/50479321148/job/155757720021) passed. The original hosted recovery attempt hit a registry rate limit. A retry of that exact job on the same candidate completed with all 13 [sanitized recovery checks](server-recovery.json) passing. The source and restored image IDs match. See [the retry job](https://github.com/EA-Agentic/company/actions/runs/50479321148/job/155765320151) and [archived report](https://github.com/EA-Agentic/company/actions/runs/50479321148/artifacts/17307985345). The local clean install timed out fetching Alpine build packages. The second local clean build and local private-server build were stopped after exact-candidate hosted installation and recovery were verified. Both local installs used a dedicated named project and random loopback ports. No local restore verdict was inferred from image compilation. The original user stack was outside all Compose commands. The offline terminal workbench image and its real no-network job passed locally. The role-file helper uses the pinned digest from the tested repository script.

### Production Web and browser

```bash
npm --prefix apps/web ci --no-audit --no-fund
npm --prefix apps/web test
npm --prefix apps/web run build
npm --prefix apps/web run preview -- --host 127.0.0.1 --port <unused-loopback-port> --strictPort
python scripts/smoke_workspace_recovery_browser.py --base-url <preview> --output browser-recovery --chrome <installed-chromium>
python scripts/smoke_m2_forms.py --base-url <preview> --output browser-forms --chrome <installed-chromium>
python scripts/smoke_mission_delivery_browser.py --dist apps/web/dist --chrome <installed-chromium> --output browser-delivery
python scripts/smoke_m2_decisions_browser.py --base-url <preview> --output browser-decisions --chrome <installed-chromium>
PYTHONPATH=apps/api:apps/api/tests:scripts python docs/acceptance/assets/m2-f8df078a/normal_forms.py browser-seeded-forms <installed-chromium>
python scripts/smoke_workspace_journeys_browser.py --output <new-directory> --chrome <installed-chromium> --port <unused-loopback-port>
CHROME_EXECUTABLE=<installed-chromium> PYTHONPATH=apps/api:apps/api/tests:scripts \
  python -m pytest -q docs/acceptance/assets/manual-task-recovery/test_browser.py
CHROME_EXECUTABLE=<installed-chromium> PYTHONPATH=apps/api:apps/api/tests:scripts \
  python docs/acceptance/assets/config-journeys/browser.py
```

The four real API form creations each returned 201 exactly once. The normal [Mission creation route](created-mission-390-light.png) opened the durable record. The production React delivery script inspected [revision 1](delivery-390-dark-review.png), downloaded the exact 58 fixture bytes, recorded a projected request for changes and suppressed content and download after revocation. Its [revoked view](delivery-1366-light-revoked.png) shows an unavailable revision. It also shows the long synthetic list title wrapping the narrow Unavailable label, an observation without a scope failure. The [case inventory](results.json) identifies the document SHA-256 separately from any real work product. Decisions and revision writes in that slice are intercepted.

The production React recovery matrix passed all 160 cases. The seeded Local worker route passed all 21 primary checks in each original attempt, with three deterministic provider calls per attempt. Its extra Assistant branches failed at [320×740 dark](assistant-focus-1-320-dark.png) and [320×740 light](assistant-focus-2-320-light.png), respectively. After activating Create task by keyboard and receiving an injected 409, Refresh actions appeared without receiving focus. The assertion is `scripts/smoke_workspace_journeys_browser.py:563`. The helper reports a top-level FAIL because the exception is outside its 21 primary case counters. This packet preserves the assertion as a named failure. The second run did not reach the 320 dark Assistant branch. Real service recovery, real provider, actual zoom and human visual approval were outside the browser fixtures.

The narrow [focus fix](https://github.com/EA-Agentic/company/pull/260) moves focus after React commits the error view. The separately committed fix tree passed the unmodified browser script, all six Assistant recovery profiles, 142 web tests and production build. [Exact fix checkout and results](fix-retest.json). The fix tree is excluded from all original-candidate counts.

The initial local manual-task invocation recorded three passes and 19 environment failures because the default Chromium headless-shell executable was missing. The supported CHROME_EXECUTABLE setting selected the installed browser, without a test or assertion change. The same 22-case selection then passed all cases on this candidate. The original environment attempt remains in the check inventory and is excluded from product failures in the table.

### Live model and human review

[Preflight projection](live-preflight.json). A new synthetic workspace exposed zero connections, no model binding and no configured budget. The actual Agent was read from the workspace API after seeding the synthetic Writer. The preflight created the workspace through `POST /api/workspaces` with the blank blueprint and the Writer through `POST /api/workspaces/{workspace_id}/organization/agents`. It read the workspace Agent list, and then used `GET .../model-connections`, `GET .../model-connections/agent-bindings/{agent_id}?include_consultation_readiness=true` and `GET .../model-connections/budget-policy/current`. Read-only readiness returned `MODEL_NOT_CONFIGURED`. No approved price revision, capacity, spending ceiling or authorized independent human reviewer was supplied. No credential lookup in an existing operator profile, live probe or live send occurred.

There are zero paid sends, zero input/output tokens and zero recorded cost for this verification. Provider, model, configuration, price, native live Run, source/tool receipt, artifact revision and human review identifiers remain unpopulated. The intended live journey stays blocked through initial deliverable, independent bounded rework and exact acceptance. Once the authorized disposable profile and reviewer are available, revalidate the fixed integration candidate, confirm its quote and run the complete GATE-02 protocol. Keep each future real receipt bound to that candidate and distinguish it from the deterministic responses above.

## Compatibility and review

The acceptance packet changes only GATE-02 evidence. Candidate code and schema identity are pinned in the receipts. No migrations or application changes are carried by this verification branch. The frontend fix has independent source and receipts. Neither the accepted prerequisites nor any M3 entry was rewritten. GATE-02 remains in progress pending the final live journey and a fresh post-fix exact-candidate check. The PR is for independent review.
