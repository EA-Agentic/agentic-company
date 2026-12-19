# GATE-01 · Workspace usability

**Accepted for M1 on 19 December 2026.** The twelve prerequisites below have matching accepted ledger revisions. This decision covers the ordinary Local entry paths, scoped API behavior and the built frontend. Product-wide owner review, live inference, deployment and release qualification remain separate.

[Integrated source](https://github.com/EA-Agentic/company/commit/b38fbaa61a81521514334e1e633f0d4b7b1aff35) · [Test change #250](https://github.com/EA-Agentic/company/pull/250) · [CI run](https://github.com/EA-Agentic/company/actions/runs/50462468235) · [Named receipts](assets/gate-01-b38fbaa6/selection.json)

The tested merge preview `c6dd39b9df7c63566e4afa327d91a9e6639c6d66` and integration commit `b38fbaa61a81521514334e1e633f0d4b7b1aff35` share tree `dabdffc9c3cb5c94737199eb79f0c265f9290171`. The Local receipt and intercepted browser report independently identify the checkout. The hosted jobs used Ubuntu 24.04, Python 3.12 and Node 24. The production web build ran against disposable SQLite services and separate read-only fixtures.

## Required checks

| Gate | Executed | Failed | Skipped | Reviewed result |
| --- | ---: | ---: | ---: | --- |
| Plan | 35 named tests | 0 | 0 | Four nested subtests bring the JUnit suite total to 39. The checkout also passed `make check`. |
| API unit | 38 | 0 | 0 | Action readiness, stale start, permission denial, foreign scope, missing configuration, unknown state and read-only behavior. |
| API scope | 3 | 0 | 0 | Overview counts respect actor visibility, revocation, project links and workspace boundaries. |
| Web | 142 tests + 1 build | 0 | 0 | `npm test` and `npm run build` in apps/web. The ledger records two command outcomes. |
| Browser | 7 named Local paths + 2 native zoom cases | 0 | 0 | Four setup journeys and three workshop journeys have individual ledger records. The zoom cases are supplemental measurements. |

The browser job passed 16 pytest cases including the scoped suite wrapper. Separate batches passed 150/150 intercepted checks and 21/21 Local journeys. Do not add the nested selections to the job totals. [Local artifacts](https://github.com/EA-Agentic/company/actions/runs/50462468235/artifacts/17299517322) and [fixture artifacts](https://github.com/EA-Agentic/company/actions/runs/50462468235/artifacts/17299965743) are time-limited. The selected screenshots and receipts below are tracked. Broader API and script suites had 1360 passed, 185 skipped and 317 passed, 1 skipped. Their skips carry no acceptance credit.

## Observations and failure cases

- **Manual entry without a key.** The browser created a workspace and task, reopened it after API restart and separately exercised the shipped workshop. Starting a review kept its dependent task blocked. Exactly two progress writes, one completion report and two surviving tasks after reseed and reload rule out premature unlock or duplicate creation. [Unlocked task](assets/gate-01-b38fbaa6/dependency-390.png)
- **Lost request during setup.** Keyboard entry from Home preserved the text, selected project and synthetic agenda through [Setup](assets/gate-01-b38fbaa6/setup.png) and [return](assets/gate-01-b38fbaa6/return.png). No upload or write occurred during that round trip. A separate text-only save checked the configured quote without confirming it.
- **False readiness or totals.** The rendered Home summary matched two scoped items. A saved request showed [blocked](assets/gate-01-b38fbaa6/entry-390.png) without a binding and [ready](assets/gate-01-b38fbaa6/entry-1366.png) with one. Both matched the API directly. Only the ready case enabled confirmation. Intercepted checks covered empty and failed review counts. The scoped tests covered stale authorization and cross-workspace reads.
- **Narrow screens and keyboard.** Enter opened the context controls and continued the draft. Chromium reported a native zoom factor of 2 and a change from 1440 to 720 CSS pixels in both themes without document overflow. [Dark Home](assets/gate-01-b38fbaa6/zoom-dark-home.png) · [Light Assistant](assets/gate-01-b38fbaa6/zoom-light-assistant.png). Secondary shortcuts can scroll within their strip.
- **Production versus prototype.** Compared the built [desktop](assets/gate-01-b38fbaa6/work-light-1366x768.png) and [mobile](assets/gate-01-b38fbaa6/work-light-390x900.png) routes to the [FND-05 reference](../plan/VISUAL_TARGET.md#december-6-work-comparison). The desktop rail, task tabs, search and stacked mobile rows remain recognizable. Production shows three scoped tasks with owners and states instead of six illustrative rows. [Home](assets/gate-01-b38fbaa6/home-dark-390x900.png) leads with a request and review count. [Mission](assets/gate-01-b38fbaa6/mission-dark-390x900.png) separates approved plan, next action and recorded results. This is a technical review of screenshots. No new human approval is recorded.

The reviewed diff adds browser checks only. It leaves API contracts, permissions and migrations unchanged. Reverting the test change removes coverage without changing stored data. The separate Local worker used a deterministic response. No paid provider was used.

## Prerequisite records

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

## Optional full-stack reproduction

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

