# DEL-05 parent consultation

The child produced a synthetic native answer through the model dispatcher. Its document was explicitly attached, independently reviewed and returned. The current parent shows zero outstanding delegated children and the expected immutable document receipt. A parent consultation selecting the exact returned collaboration then gets HTTP 409, `Verified child return required before continuation`. `mission_tasks.py` and `collaboration_worker.py` accept an advisory return in that path. `MissionTaskBoard.tsx` only offers the consultation action for an advisory return.

[Reproduction](test_parent_document.py) and [original measured failures](baseline.json) use a disposable, freshly populated workspace and an injected provider. Both database selections run the full normal API setup. Parent delivery remains incomplete at this baseline. The scope of this evidence is selection for an authenticated parent follow-up, not a third-party provider call.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
case=docs/acceptance/assets/document-parent-20261214/test_parent_document.py
python -m pytest -q "$case"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-parent.xml "$case"
```

At `c046fb9beadd69a4b6a076fb6f6087f47c4f5ede`, three additional cases verified that changing only the child Project, the accepted recipient state or the child Task version makes the previous receipt unavailable. The parent waits for that child again and the interaction listing withholds the previous digests. Both [database runs](fences.json) passed all three. The SQLite filter deselected the separate original failing positive-consumption case. These scope checks do not change that verdict.

## Implemented consultation

The parent selects both the original delegation and the reviewed receipt digest. The API checks the selecting principal, accepted specialist and current source. A restricted advisory worker reads the bounded document only after a claim. The model worker can check current authority without reading the raw artifact or receipt table. A withdrawal after a provider send prevents publication and retains the observed accounting outcome. Workers used injected local provider responses.

| Requirement | Executed selectors |
| --- | --- |
| Exact delivered document, immutable receipt and idempotent selection | `test_parent_uses_document_from_an_admitted_delegated_leaf`, `test_parent_consultation_uses_exact_reviewed_document` |
| Current source at claim, reservation and publication, no second send | `test_parent_document_consultations.py`, including all three advisory-model bridge cases |
| Role change, review replacement, outside Workspace, stale receipt | `test_signed_browser_review_and_return_recheck_independent_membership` |
| Child version, Project mismatch and unaccepted recipient | `test_parent_withholds_previously_accepted_document_when_scope_changes` |
| Pending children, accepted handoff and maximum depth | `test_parent_advisory_review_cannot_bypass_accepted_child`, `test_nested_delegation_stops_at_three_hops_and_keeps_parent_owner`, `test_handoff_updates_task_only_after_accepted_recipient_response` |
| Compatibility and migration | `test_parent_consultation_uses_only_a_verified_child_return`, `test_parent_document_migration.py` |

This consultation accepts one direct, accepted delegation, a workspace-shared text document of at most 2,500 bytes, one untooled first-turn source and the original recipient. Project-specific, nested and input-augmented documents are outside this worker payload profile. The existing document-review and advisory-handoff contracts remain independently available. Migration 0147 retains the existing advisory receipt foreign key and creates a separate immutable binding. A populated downgrade refuses to discard retained evidence. An empty downgrade restores the prior model-worker claim function.

Source `dcc53c3d23a06c8585f1387e00e01f772f2c9ad2` exposed one additional PostgreSQL failure: the send-time predicate required a delegation still in its `child_created` state after the reviewed handoff had already transitioned to `returned`. The settled-source check now pins the exact original admission, actor, current contract, child, parent and returned collaboration. Earlier during implementation, a pre-reservation revocation was detected only after the PostgreSQL provider adapter ran. The restricted claim function now checks current authority inside the reservation transaction.

## Results and reproduction

At `b9634e5222a940f14d24503c536504df99389c22`, [SQLite](sqlite.json) passed 34 cases and skipped seven separately configured PostgreSQL selectors. [Restricted PostgreSQL](restricted_postgres.json) passed all 21 selected cases, including migrations against a separate real database. [Intermediate failures](intermediate-results.json) retain the source and observed outcome for earlier attempts. The [browser checks](browser.json) on production assets passed all four desktop/mobile, light/dark combinations. Each case selected the exact returned revision and posted the expected receipt and recipient once. Browser transport was intercepted; the independent service suites used the normal API and database roles.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
cases="apps/api/tests/test_parent_document_consultations.py apps/api/tests/test_parent_document_migration.py apps/api/tests/test_task_document_returns.py"
python -m pytest -q apps/api/tests/test_task_interactions.py apps/api/tests/test_advisory_model_bridge.py $cases
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-parent.xml \
  'apps/api/tests/test_task_interactions.py::test_parent_consultation_uses_only_a_verified_child_return[none-postgres]' \
  'apps/api/tests/test_task_interactions.py::test_parent_consultation_uses_only_a_verified_child_return[claim-postgres]' \
  'apps/api/tests/test_task_interactions.py::test_parent_consultation_uses_only_a_verified_child_return[finish-postgres]' $cases
npm --prefix apps/web run build
python3 scripts/smoke_task_document_browser.py --dist apps/web/dist --chrome "$CHROME_BIN" --output /tmp/document-parent-browser
```

The first hosted recovery rehearsal on validation head `79eaff38772ee19b31337011b0ecf2656d1b85d0` stopped at restored role provisioning. The real restore uses `pg_restore --no-acl`, which restores a PostgreSQL function's default PUBLIC EXECUTE. Provisioning now explicitly revokes that default on the three scope functions and the internal claim implementation before granting the narrow roles.
