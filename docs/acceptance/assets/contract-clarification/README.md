# Returning a conflicting Mission contract

PR #161 builds on integration commit `ff459761e56fdf2506dd320df53905e6d7714bfa`. The two-database regression set ran on `b7965eb425e75f19aba66ede89acf9d9b3210edd`. The UI review follow-up `4ab40609b0827e05cd38baa7e18eedfe0197f51d` changed the frontend and browser fixture only.

Open an approved Mission, expand **Plan and acceptance criteria**, then open **Review contract requirements**. A reviewer can identify the requirements and ask a specific clarification question. That retires the exact draft. Its saved evidence, previous approved contract and existing Task pins are preserved. An editor can amend the identified requirements and their criteria with a change summary. The draft must have fresh validated coverage before a reviewer may approve it. The panel can reuse a previous mapping after the editor inspects it. Clients can supply a new mapping through the coverage API. Under OIDC, the author cannot independently review their own draft.

The coverage endpoint accepts a mapping to identified Tasks and checks. The review UI submits the exact contract and coverage hashes. If coverage changes while the reviewer is reading, the server refuses approval. Refreshing then requires a new confirmation. The explicit review route takes a question, exact digest and identified requirements. This workflow covers conflicts raised by reviewers in arbitrary prose. The automatic matcher is limited to the supported exclusive formats and cardinality predicates.

## Database reproduction

From the repository root, with the API test dependencies installed and the repository PostgreSQL rehearsal prerequisites available:

```bash
export PYTHONPATH=apps/api:apps/api/tests:scripts
cases=(
  apps/api/tests/test_mission_contract_approval.py
  apps/api/tests/test_mission_contract_clarification.py
  apps/api/tests/test_native_continuation_migration.py
  apps/api/tests/test_contract_clarification_migration.py
  docs/acceptance/assets/compact-thread-20261207/a04/test_plan_coverage.py
  docs/acceptance/assets/continuation-rerun-20261213/test_contradictory_format.py
  docs/acceptance/assets/task-continuation-20261207/contract-roles/test_rule_boundaries.py::test_explicit_delivery_bounds
)
python -m pytest -q --junitxml=/tmp/mission-contract-sqlite.xml "${cases[@]}"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/mission-contract-postgres.xml "${cases[@]}"
```

[Measured cases](database-results.json). SQLite passed 15, with the restricted PostgreSQL privilege check skipped. Restricted PostgreSQL passed all 16. Both commands exited 0. The suite exercised disjoint and touching ranges, conflicting exclusive formats, malformed mappings, a cyclic graph, OIDC reviewer separation, an unchanged draft, preserved Task pins, approval after clarification and guarded migration/restore. Historical failure evidence for [exclusive formats](../../continuation-rerun-20261213.md) remains available.

## Real API browser reproduction

Use Node 24, the API test dependencies, Python Playwright, and Chrome at `/usr/bin/google-chrome`. Each viewport gets a new SQLite fixture and an ephemeral loopback port serving the production build and actual API.

```bash
npm --prefix apps/web ci
npm --prefix apps/web test
npm --prefix apps/web run build
PYTHONPATH=apps/api:apps/api/tests:scripts python docs/acceptance/assets/contract-clarification/browser.py
```

An early browser run timed out looking for the exact accessible name of the amended requirement. The label and original selector were corrected. The Node 20 web test invocation also failed to load TypeScript tests (97 passed, 14 failed). The repository CI specifies Node 24, which passed all 139 tests without skips. The Node 24 production build and both real API browser cases passed at the follow-up commit, with exit code 0. Browser checks cover the Mission page at 390 × 844 and 1280 × 844, with return for clarification, revision, editor coverage confirmation, stale reviewer rejection, renewed confirmation, approved Task pin, access invalidation, no page errors and no horizontal page overflow.
