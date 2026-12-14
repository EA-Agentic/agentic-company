# Configuration design journey and extension freeze review

The native Settings and Team journeys were inspected with synthetic records on the built React application and real FastAPI/SQLite routes. The approved shell remains the visual reference. The static design prototype is illustration only. The captures below came from the running application.

| Observed state | Narrow (390 × 844) | Desktop (1280 × 844) |
| --- | --- | --- |
| Initialized empty tree, change list and release list | [Empty](assets/config-journeys/empty-390.jpg) | [Empty](assets/config-journeys/empty-1280.jpg) |
| Exact candidate, typed diff, unrun evaluation | [Review](assets/config-journeys/review-390.jpg) | [Review](assets/config-journeys/review-1280.jpg) |
| Structural evaluation and actual per-check results | [Evaluation](assets/config-journeys/pipeline-390.jpg) | [Evaluation](assets/config-journeys/pipeline-1280.jpg) |
| Source branch moved, review withheld | [Stale](assets/config-journeys/stale-390.jpg) | [Stale](assets/config-journeys/stale-1280.jpg) |
| Release bound to a protected commit | [Release](assets/config-journeys/release-390.jpg) | [Release](assets/config-journeys/release-1280.jpg) |
| Exact Agent revisions and field-level diff | [History](assets/config-journeys/agent-diff-390.jpg) | [History](assets/config-journeys/agent-diff-1280.jpg) |
| Non-member, inaccessible workspace and hidden metadata | [Access](assets/config-journeys/forbidden-390.jpg) | [Access](assets/config-journeys/forbidden-1280.jpg) |

The populated desktop view uses the existing seven-destination shell, typography, outlined controls and section hierarchy. On narrow screens the shell collapses and exact hashes wrap within panels. An empty release list is shown only after a successful read. An unrun evaluation is labeled explicitly. Moving the source prevents approval of its old candidate; the view directs the reviewer to preview the current revisions. A keyboard Enter compared Agent v1 and v2. Both widths rendered the actual release digest, candidate, positive structural checks, and hidden-data state without horizontal page overflow. The fixture verifies the branded image loaded. Earlier rehearsal exposed the fixture serving HTML for the brand image and its protected API denying direct SPA fallback; the corrected harness serves built assets while retaining the complete authenticated API middleware.

The recorded local release review is explicitly labeled as local confirmation. Denial uses a non-member with a signed identity on a separate OIDC-mode application and a disposable test identity transport. Its API rejects the branch request and the browser hides the workspace and resource controls. This review covers the design brief and actual supported journeys. Product-wide human approval, external functional evaluation, production promotion and the supplemental redesign have separate ownership and evidence.

## Reproduction

Build the web application with its pinned dependencies, then run `python docs/acceptance/assets/config-journeys/browser.py` from the repository root with `PYTHONPATH=apps/api:apps/api/tests:scripts`, Playwright and its installed Chromium. Set `CHROME_EXECUTABLE` to use a separately installed Chrome. CI stores these synthetic screenshots in the Local API journey artifact. Each run creates fresh fixtures. Set `CONFIG_JOURNEY_CAPTURE_DIR` to a disposable directory when retesting subsequent revisions.

The source of the production Skill activation, release rollback and historical Run provenance is documented in [the runtime Skill report](RUNTIME_SKILL_ACTIVATION.md). Scope the design gate independently from acceptance of other managed resource kinds or the whole release system.

## Candidate verification

Source `c603b022bcf30a012ffcff9056c4b85c82f4887e`, tree `6355de569d0a25e2d86003e85785361c8388be4c`, ran the following checks after integrating the scoped browser-fixture fix and concurrent develop changes.

| Check | Result |
| --- | --- |
| React production build and four real-API browser groups | Passed. Seven states at each width, 14 captures, zero skipped groups. |
| SQLite activation, migration and Run inspection | Six tests passed in 21.55 seconds with zero skips. |
| Disposable restricted PostgreSQL | Three tests passed in 12.34 seconds with zero skips. |
| Both canonical plan validators and their test modules | Both validators passed. 45 tests and four subtests passed. |
| Public language, diff whitespace and strict MkDocs | Passed; strict build finished in 4.43 seconds. |

The full SQLite selector set is `apps/api/tests/test_config_runtime_activation.py apps/api/tests/test_runtime_activation_migration.py apps/api/tests/test_run_inspection.py docs/acceptance/assets/compact-thread-20261207/provenance/test_run_pin.py`. Use `python -m pytest -q` with these paths. The PostgreSQL command uses `python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/config-pin-results.xml` with the activation and exact Task selectors in the first module and the standalone Run-pin test. The restricted database used the repository's API and worker roles.

The exact Task case bound a two-item release manifest to the admitted Run and compared its dependency hash with the source manifest. Actual Run inspection exposed the Agent version and Skill revision. Disabling the Agent before worker dispatch cancelled the Run with zero model calls. The stored Run and Task release remained pinned. The separate scope check used authenticated owner and foreign principals, redacted tool data and a legacy Run without a pin. No external provider, production account or production deployment was involved.

## Foundation extension freeze

Commit `bf02ede9c833174304c9a953edfd33446e86cc3d` (tree `42ef53e9116865ce2bcb2eb2c6e5b5a99ce1df14`) already contains the qualifying E-FND-04 receipts. A separate freeze check verified the accepted receipts for E-FND-01/02/03/04, GATE-00 and A-01/02. Both plan validators, all 45 plan tests and four subtests, the public-language check, diff whitespace and strict docs passed on that commit. The IDs and statuses of all 100 core cards matched integrated develop. The two previously missing work-in-progress source pins now identify their original implementation commit. All 54 ecosystem cards have a unique domain owner and documented failure cases, and all 17 assurance contracts declare ownership, scope and failure cases. In-progress rows have both a branch and full source SHA. The scoped credential-marker check found no private key, provider-token, JWT or AWS access-key value in extension briefs, program definitions or this report. Captures contain generated fixture records only.
