# GATE-01 · Workspace usability

**Verification in progress.** See the [integration checkpoint](../plan/master/FINAL_COMPLETION_REPORT.md). The [core ledger](../plan/progress.json) at [7618e4e565f1](https://github.com/EA-Agentic/company/commit/7618e4e565f1768dae7504115897793375c7948c) records all twelve prerequisites as done. The [card](../plan/backlog.json) requires fresh integrated evidence. The following references establish eligibility to start review.

| Card | Prerequisite | Recorded commit |
| --- | --- | --- |
| FND-02 | Freeze additive shared contracts against actual services | [9dcbfa0c](https://github.com/EA-Agentic/company/commit/9dcbfa0ce1a8af04dfc0123a33f71ba08d3d896c) |
| GATE-00 | Verify implementation baseline and contract evidence | [5708a9e7](https://github.com/EA-Agentic/company/commit/5708a9e73750b59d10943275768174869dc973b0) |
| UX-01 | Capture production journey baseline | [49bda7f7](https://github.com/EA-Agentic/company/commit/49bda7f792c94aa3c103bd663e639f45766b4eb1) |
| UX-02 | Migrate semantic tokens and shared primitives | [5f3ff560](https://github.com/EA-Agentic/company/commit/5f3ff5603374a629d7e61f155a10ef9994cc0f1f) |
| UX-03 | Make shell readable and navigation persistent | [93be6c7d](https://github.com/EA-Agentic/company/commit/93be6c7dc802b3ecb9073aefce2b47389b35c6d0) |
| UX-04 | Add local page and action command menu | [1da0f8bf](https://github.com/EA-Agentic/company/commit/1da0f8bf28579b8cfbcef25d76bd11cec25f8689) |
| UX-05 | Design first-use Home and starter task | [1939604e](https://github.com/EA-Agentic/company/commit/1939604e41d33de53fbb68e87cebdb05d42bf6dd) |
| UX-06 | Prioritize returning Home decisions and continuation | [a40d221a](https://github.com/EA-Agentic/company/commit/a40d221a2f528e70ff97eac919b549e5dd07ed17) |
| UX-07 | Preserve request and attachments across entry paths | [b1156a7a](https://github.com/EA-Agentic/company/commit/b1156a7a37f717806356fc9fce2c0e9bc4cffbbc) |
| UX-09 | Compose uniform action readiness from server authority | [c100d51f](https://github.com/EA-Agentic/company/commit/c100d51fd5d1a712087e9ab9825299bfd50c9cf4) |
| API-01 | Project action-specific readiness from existing preflight services | [41c433d5](https://github.com/EA-Agentic/company/commit/41c433d5f9c86812b159272464562001a994b2c1) |
| API-02 | Return truthful scoped Agent and work summaries | [cd3e80ff](https://github.com/EA-Agentic/company/commit/cd3e80ff3414bb4e16de6ac54d161efab9bc1912) |

## Run on a clean disposable checkout

Record the clean integration SHA, image revisions and database version. Use a fresh loopback Local stack with synthetic data. Follow [deployment](../DEPLOYMENT.md) and [validation](../plan/VALIDATION.md) for dependencies. Stop if checkout and runtime disagree.

```bash
set -eu
candidate=$(git rev-parse HEAD)
test -z "$(git status --porcelain)"
python3 scripts/program_plan.py validate
python3 scripts/program_plan.py status
make local-init
make local-doctor
make local-up
make local-smoke
python3 scripts/demo_workspace.py
```

Use the Workspace UUID in the printed sample URL. Set WORKSPACE_UUID and CHROME to that UUID and your local Chromium executable. Run the following in the same shell.

```bash
python3 scripts/ux1_acceptance_suite.py \
  --workspace-id "${WORKSPACE_UUID:?}" --chrome "${CHROME:?}" \
  --with-build --with-performance --capture-review \
  --expected-web-revision "$candidate" \
  --report ".local/ux-audit/$candidate/regression.json"
```

Review the [runtime report](https://github.com/EA-Agentic/company/blob/7618e4e565f1768dae7504115897793375c7948c/scripts/ux1_local_evidence.py) separately. A Web match alone cannot confirm the API and worker revisions. The fixture batch separates omitted cases from scheduled cases that never ran. A RUNNING snapshot after interruption is incomplete. Keep raw logs private and attach reviewed, redacted artifacts only.

## Integrated review checklist

| Required observation | Failure that keeps the gate open | Evidence still needed |
| --- | --- | --- |
| Start at Home and compare readiness and queue counts to the same scoped API data. | Stale counts or a false Ready badge after a scope change. | API unit and scope results plus populated, empty and denied screens. |
| Follow the [workshop](../WORKSPACE.md) without a model key. Complete the manual review, check the dependent task, then reload. | Model setup blocks manual work or the dependent task starts early. | Before and after state on the real Local service. |
| Enter a draft and synthetic attachment, inspect configured model readiness and return from setup. Stop before dispatch. | Lost text, project, attachment or missing explanation of a blocker. | Evidence for both configured and unavailable states. Keep intercepted fixtures separate. |
| Start and return by keyboard on laptop and narrow screens, including a failed action. | Focus loss, unreachable controls or page overflow. | Production-route captures at 1366×768, 1440, 1024, 390 and 320 CSS pixels, zoom and theme checks per [UX spec](../plan/UX_SPEC.md). |
| Compare the actual result to FND-05. | Prototype-only screenshots or missing revision, role, viewport or fixture provenance. | Independent review with remaining differences including [#114](https://github.com/EA-Agentic/company/issues/114). |

For each of plan, api-unit, api-scope, web and browser record the exact revision, command, executed, passed, failed and skipped counts and artifact paths. Include diff, compatibility, scope, recovery and migration impact. Keep acceptance open until every required outcome is reviewed. Provider calls and product-wide visual approval are separate decisions.

## Workshop dependency regression

Run the production browser CI job or use its built frontend and API environment with `PYTHONPATH=apps/api:apps/api/tests:scripts python -m pytest -q docs/acceptance/assets/manual-task-recovery/test_browser.py -k keyless_workshop`. The Local test uses a new SQLite database for each viewport. It checks the dependency before and after the first task starts, saves a completion report, seeds the sample again and reloads the dependent task. The Local journey artifact includes screenshots and a receipt under `workshop/`. Inspect the actual run before citing results. This check covers manual reporting only.
