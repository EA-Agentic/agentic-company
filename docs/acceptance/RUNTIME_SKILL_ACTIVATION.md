# Runtime Skill activation verification

Reviewed PR #157 at develop `ff459761e56fdf2506dd320df53905e6d7714bfa`. Its native Task admission requires an explicit candidate to match active configuration. PR #163 introduces a separately confirmed, protected transition of the live Skill pointers in a designated workspace. See [runtime contract](../plan/RUNTIME_SKILL_ACTIVATION.md) and [observed results](assets/runtime-skills/results.json).

| Gate | Exact tested revision | Observation |
| --- | --- | --- |
| SQLite API, permission, recovery, migration and compatibility | 249b3b47153e6013dcec24f8227511a31cc9f680 | 8 passed, 0 failed, 0 skipped |
| Disposable PostgreSQL 17 with restricted API/model roles and dedicated owner migration rehearsal | 249b3b47153e6013dcec24f8227511a31cc9f680 | 4 passed, 0 failed, 0 skipped |
| Frontend unit suite on Node 24.21.0 and production build | dcb280ebee2719335a4cccd6dd7d25872a1fcb44 | 139 passed, 0 failed, 0 skipped. TypeScript and Vite built successfully. |
| Chromium, built frontend, real API, fresh SQLite, 390/1280 px, light/dark | e79380fd04d22935b6ea775ff9a81fd6eb5c09a2 | 4 of 4 Settings journeys passed, including readback of all three transitions and no page-level horizontal overflow |

The API checks establish concurrent compare-and-swap, rollback after an injected receipt failure, request replay after commit, inactive-Skill protection, immutable historical Run inspection after rollback, and the native Task's validation selection on quote, confirmation and replay. The owner migration check exercised an existing workspace, an empty downgrade, and refusal to discard a populated 0143 receipt. The restricted PostgreSQL fixture directly checked that the API may insert and read receipts and cannot update or delete them. The model worker had none of those four privileges. The browser restored the prior Skill and read its active revision through the API.

Earlier attempts exposed a test fixture reading a merge response's commit ID from the wrong field, an environment without Playwright, and a 390px failure with the open configuration panel. At that width an unbroken release digest expanded the implicit grid column to roughly 539px. The test kept the original overflow assertion. A bounded column and wrapping the digest corrected the layout. Running the web suite with Node 20.20.0 yielded 97 passes and 14 failures because the test runner could not import TypeScript modules. The supported Node 24 rerun is recorded above.

## Reproduction

Use the repository Python environment, Playwright and Chrome for the browser, and a local Docker daemon for the PostgreSQL rehearsal. Set `PYTHONPATH=apps/api:scripts:apps/api/tests` at the repository root. The fixture creates a temporary database and supplies its scoped runtime workspace ID.

```sh
python -m pytest -q apps/api/tests/test_config_runtime_activation.py apps/api/tests/test_runtime_activation_migration.py apps/api/tests/test_config_repository_replay.py apps/api/tests/test_runtime_prompt_skills.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/runtime-skills-pg.xml apps/api/tests/test_config_runtime_activation.py::test_protected_runtime_activation_and_rollback apps/api/tests/test_config_runtime_activation.py::test_reviewed_validation_selection_binds_exact_native_task apps/api/tests/test_runtime_activation_migration.py apps/api/tests/test_config_repository_replay.py
npm --prefix apps/web ci
npm --prefix apps/web test
npm --prefix apps/web run build
python docs/acceptance/assets/runtime-skills/browser.py
```

These cases use synthetic data. Full protected environment isolation, activation of other typed resources and broad upgrade/readiness gates remain outside this evidence. No external provider call or production release was part of these checks.
