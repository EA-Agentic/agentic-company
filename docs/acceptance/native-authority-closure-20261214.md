# Continued Tasks and durable documents

Production corrections from #162, #165 and #169 are exercised together. The final matrix used `ba1443145e215e5bc14f30ad376df4d86dc41a02`. Its API, migrations and test tree also match the PR's integration of the merged #169 and #171. The model transport is injected. PostgreSQL uses a disposable, freshly migrated database, distinct fixture, API and worker accounts, and the repository role policy.

| Requirement | Evidence |
| --- | --- |
| Fresh intent on the same Task attempt | `test_same_attempt_lifecycle` drives a proved-unsent parent into a confirmed and dispatched child. Document and input-required results keep the parent/child lineage. `test_completed_child_rework_uses_exact_run` checks historical isolation. |
| Duplicate requests, cumulative allowance and known receipts | `test_paused_before_first_send_resumes_once_and_stays_with_its_turn`, `test_resume_preserves_tool_receipt_and_historical_parent` and `test_credit_continuation_keeps_distinct_budget_unit` cover replay and the original budget unit. |
| Changed inputs/authority, model or policy, stale Task, modified checkpoint | The stale-confirmation matrix, scoped quote, increased-price denial and worker integrity checks exercise admission. The two continued-Task withdrawal checks exercise actual worker send and publication under the parent's exact source inventory. |
| Unknown previous send or result | `test_stop_boundary`, `test_resume_denies_revoked_or_indeterminate_parent` and the unknown lifecycle check verify that an attempted or ambiguous call cannot be replayed as a new send. |
| Bounded native text through normal delivery and download | `test_inline_task_child_delivery` and `test_current_settled_response_attaches_and_returns_exact_reviewed_bytes` dispatch a test-injected model then inspect the Task, cited source, retained bytes, independent decision and reviewed return. Invalid shape, oversized output and invalid Unicode remain covered. |
| Immutable draft and revision, conflict on changed replay | `test_new_document_revision_preserves_reviewed_bytes` and `test_exact_document_replay_conflict_and_source_withdrawal` preserve both history and exact content. |
| Revocation before and after production, direct content access | `test_dispatch_and_delivery_follow_exact_source_inventory` covers changed Knowledge, skill and artifact authority. Both document details and direct content are denied after withdrawal. An independent ordinary upload with identical bytes remains accessible. |
| Markdown content remains literal | The [retained desktop/mobile literal-content matrix](delivery-closure-20261214.md) exercises the preview component. Its browser responses were intercepted. Three [historic real-API browser scenarios](continuation-rerun-20261213.md) separately exercised final document, input-required and unknown outcomes. |

The corrected SQLite matrix passed 70 checks and skipped one PostgreSQL-role check in 353.78 seconds. Restricted PostgreSQL passed all 70 selected checks in 308.80 seconds. Both completed without failures or errors.

## Checks and historical failures

[Original authority failures](assets/native-authority-closure-20261214/prior-failures.json) show both pre-fix continued-Task cases. The [first PostgreSQL matrix](assets/native-authority-closure-20261214/first-integrated-pg.json) records the worker unexpectedly finding another scenario's queued Task after the checkpoint check completed. The two fixtures now drain their own exact submissions through ordinary dispatch. The [first SQLite matrix](assets/native-authority-closure-20261214/first-integrated-sqlite.json) separately records the database-role-only skip. The corrected [SQLite](assets/native-authority-closure-20261214/sqlite.json) and [PostgreSQL](assets/native-authority-closure-20261214/restricted_postgres.json) reports contain every selector, result, duration and tree. The PostgreSQL-specific permission check runs under its actual database role.

Reproduce the two runs from the tested tree with the API test dependencies and a local Docker PostgreSQL image. The test-specific fixture owner sets up data. Restricted workers use the supplied role URLs. The pure document-reference selector is additionally included in the SQLite run.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
cases="apps/api/tests/test_task_continuation_source_authority.py apps/api/tests/test_reviewed_document_source_lifecycle.py apps/api/tests/test_reviewed_document_revisions.py apps/api/tests/test_knowledge_document_origins.py apps/api/tests/test_knowledge_origin_migration.py apps/api/tests/test_task_document_returns.py apps/api/tests/test_contract_drift.py apps/api/tests/test_native_task_text_delivery.py apps/api/tests/test_native_continuations.py apps/api/tests/test_run_capabilities.py docs/acceptance/assets/task-continuation-20261207/native docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py"
python -m pytest -q $cases apps/api/tests/test_document_reference_resolution.py --junitxml=/tmp/document-sqlite.xml
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-postgres.xml $cases
```
