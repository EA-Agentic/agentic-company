# Corrected Task continuation and regression acceptance

Production source was `1af478f9cf10694eb26e4bd12640fff0fb11bb6a`. PR #151 integrated it at `9a6cc8dac647972130f7e07e9c5c28b56fefe7df`. The [previous failed-source evidence](task-continuation-20261207.md) remains in Git. Python compilation of the admission module and API package, followed by importing the application factory from this checkout, passed before the lifecycle runs. The tests used disposable databases, restricted PostgreSQL workers and synthetic provider responses.

| Card | Disposition | Observed behavior |
| --- | --- | --- |
| RUN-06 | Open | On each engine twelve existing lifecycle cases and two added cases passed. Tests exercised exact same-attempt continuation, lost confirmation, competing requests, both budget units, prevention of repeat sends for sent and unknown outcomes, independent document review, a fresh attempt after input, rework after a completed child and changed delegated authority. Typed-final origin and withholding passed. Positive delivery of a valid referenced output still needs a supported source. Both engines allowed creating a document from a withheld result. [Typed final evidence](assets/continuation-rerun-20261213/typed/README.md), [#153](https://github.com/ehsanasadi72/agentic-company/issues/153), [#154](https://github.com/ehsanasadi72/agentic-company/issues/154). |
| UX-02 | Accepted for shared primitives | Both themes passed the 12-case component matrix, including keyboard focus return, contrast and reflow at 320 and 390 pixels. The compact and accessibility suites passed, including three attachments and multiline input at 390 by 300. Three real SQLite API/browser scenarios passed for final delivery, input and unknown outcome. Twelve additional Home measurements verified 14 px status text, 5.46 or better contrast and no horizontal overflow with populated or failed review data. [Measurements](assets/continuation-rerun-20261213/ux/readability.json). Broader [#114](https://github.com/ehsanasadi72/agentic-company/issues/114) remains separate. |
| A-04 | Open | Original cycle and mutually inconsistent count cases passed, as did explicit range boundaries. Two mandatory exclusive formats for the same delivery still produced HTTP 200, approved state and a revision-1 Task pin on each engine. Expected HTTP 409, draft and no pin. [Reproduction](assets/continuation-rerun-20261213/test_contradictory_format.py), [#145](https://github.com/ehsanasadi72/agentic-company/issues/145#issuecomment-7665911614). |
| ORG-01 | Accepted for native specialist setup | Two specialist templates, explicit scoped model binding, disabled/unconfigured readiness, provider/credential/quota blockers, destination Skill integrity, stale confirmation and customization preservation passed. The three PostgreSQL-only concurrency tests passed for create, upgrade and portable import. Configuration reads did not spend budget or dispatch a model. |

## Execution receipts

The [per-test inventory](assets/continuation-rerun-20261213/results.json) records selector outcomes, JUnit hashes and test input SHAs. The pinned subject is the production commit above. Additional commits on the validation branch add tests and evidence. The test collections overlap and should not be added together as distinct product capabilities.

- **SQLite and restricted PostgreSQL** each passed all 36 original focused cases. Eight of these cases exercise the same deterministic in-process cardinality predicate. Restricted PostgreSQL also passed 85 earlier regression and migration tests. Previous RUN-04, RUN-05 and A-03 acceptance remains valid.
- **Organization** passed 26 tests on SQLite. Its three skipped restricted-role concurrency cases were run separately on PostgreSQL and all passed. A first invocation mistyped one selector and collected no tests. The corrected invocation is recorded separately.
- **Child rework** passed twice per engine after correcting the test fixture to read delegation from its persisted admission. Each first attempt had one pass and one fixture failure. No production code was changed.
- **Frontend** passed 139 unit tests on Node 24 and built the production bundle. The first local invocation on Node 20 failed 14 loader checks. Browser validation ran 28 component and compact cases, three end-to-end Task cases, six Assistant smoke groups and 130 recovery route cases. The screenshots in this packet show the frozen compiled bundle in both themes. Browser tests used synthetic users and never contacted a live provider.
- **Scripts** passed 305 tests with one Docker-only skip and 98 passing subtests. The disposable clean installation and recovery were run separately in GitHub Actions. [CI on the corrected integration](https://github.com/ehsanasadi72/agentic-company/actions/runs/49066261461), [subsequent CI](https://github.com/ehsanasadi72/agentic-company/actions/runs/49066740276). An earlier API job was cancelled by the subsequent push. The [PR check history](https://github.com/ehsanasadi72/agentic-company/pull/151/checks) binds the final six CI jobs and the documentation build to the submitted head.
- The program validator, core validator and 98% source-start threshold remain independent of behavioral acceptance. Scoped acceptance advances to 44/171 (25.7%). Development coverage stays at 155/171 (90.6%). No release, live model operation, Native Memory activation or supplemental design activation is part of this evidence.

## Reproduction

Use the repository Python environment and export `PYTHONPATH=apps/api:scripts:apps/api/tests`. For the original 36 cases run pytest over these six inputs, then pass the same inputs to `python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/results.xml`.

```text
docs/acceptance/assets/task-continuation-20261207/native/test_same_attempt.py
docs/acceptance/assets/compact-thread-20261207/a04/test_plan_coverage.py
docs/acceptance/assets/compact-thread-20261207/org/test_role_readiness.py
apps/api/tests/test_native_role_presets.py
docs/acceptance/assets/task-continuation-20261207/contract-roles/test_rule_boundaries.py
docs/acceptance/assets/task-continuation-20261207/contract-roles/test_followup_api.py
```

The added selectors are in [child rework](assets/task-continuation-20261207/native/test_child_rework.py), [exclusive formats](assets/continuation-rerun-20261213/test_contradictory_format.py) and [typed final](assets/continuation-rerun-20261213/typed/test_typed_final.py). Reuse the [browser commands](assets/task-continuation-20261207/browser/README.md) with a loopback-only production preview. The expected failures for #145 and #154 are retained as ordinary assertions.

[Hosted run 330 and local role receipts](assets/continuation-rerun-20261213/hosted-gates.json) include 1,240 API passes and 180 skips, 305 script passes and one skip, and successful installation, recovery and browser jobs. The hosted role harness stopped at fixture startup twice, before any assertion. The same pinned role suite passed all 27 checks locally. The role job now fetches the exact manifest-pinned image as a separate logged step with one bounded pull retry. Every existing role, migration, isolation and test assertion remains in the subsequent gate.
