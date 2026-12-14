# Configuration history and current access

A native Task admitted through the regular quote and confirmation endpoints reached the worker, made one deterministic provider call and settled. Inspection identified the exact Agent revision before and after the current profile was edited. Its historical content hash remained the original hash; the newer revision had a different hash. There was no live model traffic.

A signed browser user mapped through a directory group could read the v1-to-v2 Agent diff. Blocking this principal through the managed membership endpoint withdrew access to the exact revision, diff and dependency read surfaces. The denied responses contained neither the original Agent role nor the revision hash. The administrator still received the original diff. Independent [measured provider revocation](MANAGED_REVOCATION.md) used a real Keycloak realm.

## Executed on the candidate

Commit `707e9418c3abf26db078f17360603c23f099c973`, tree `e86d81f27738135b844078c42467f13bf21e501e`.

| Gate | Actual result |
|---|---|
| SQLite and API | Five tests passed in 58.02 s, including completed native execution, withdrawal and existing release and pin regressions. |
| Restricted PostgreSQL | Five tests passed in 19.17 s. The fixture migrated the isolated database and provisioned separate API and worker roles. |
| Native browser paths | The production build passed. Four real API browser groups passed, including history comparison and non-member denial at 390 and 1280 pixels. All fourteen expected captures were created. |
| Plan and docs | Both canonical validators and the 98% source-start threshold passed. Plan test modules passed 45 tests and four subtests. Public language, whitespace and strict MkDocs passed. |

The browser entered Team, selected revisions v1 and v2, compared the exact diff and checked that a non-member could not read or operate the restricted workspace. Screenshot links show the exact candidate. [Desktop diff](assets/config-history-gate/agent-diff-1280.jpg) · [Narrow diff](assets/config-history-gate/agent-diff-390.jpg) · [Desktop denial](assets/config-history-gate/forbidden-1280.jpg) · [Narrow denial](assets/config-history-gate/forbidden-390.jpg)

The first rehearsal on commit `738eeb7446d2abffcfe5f1ec091c1c566d41288c` also passed five SQLite and five restricted PostgreSQL cases. After the contract source fence and managed membership changes were integrated, all six gate selections were repeated on the candidate above, including the migration to 0145. No focused test was skipped.

## Reproduction

Use the repository Python environment and `PYTHONPATH=apps/api:scripts:apps/api/tests`. Run the following selectors via `python -m pytest -q` for SQLite, and via `python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/results.xml` for the fresh PostgreSQL role fixture.

```text
docs/acceptance/assets/config-history-gate/test_gate.py
apps/api/tests/test_config_runtime_activation.py::test_reviewed_validation_selection_binds_exact_native_task
apps/api/tests/test_identity_revision_acceptance.py::test_agent_diff_and_dependency_metadata_require_current_workspace_membership
docs/acceptance/assets/compact-thread-20261207/provenance/test_run_pin.py
```

Build with `npm ci && npm run build` in apps/web. From the repository root, set CONFIG_JOURNEY_CAPTURE_DIR to an empty temporary directory and run `python docs/acceptance/assets/config-journeys/browser.py` with Playwright and Chromium. Set CHROME_EXECUTABLE for a compatible Chrome installation. The existing [configuration journey report](CONFIGURATION_JOURNEYS.md) documents the seven states captured at each viewport. Machine results list each selected test by name and retain counts, elapsed time and browser group output. [Machine receipt](assets/config-history-gate/results.json)
