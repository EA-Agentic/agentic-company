# Native delivery verification

Source commit `1f2b027b0c17e898e0414423d023b2e56fc1568b` in PR #162. Synthetic provider boundary. Independent reviewer principal. No external provider sends. JSON records list every collected case and outcome. The PostgreSQL harness uses separate API/model credentials, applies migrations and provisions roles. Fixture-level database selection is controlled by each test. The additional tests passed on SQLite and restricted PostgreSQL.

From the repository root with API test dependencies installed:

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m compileall -q apps/api/agentic_company
python -c 'from agentic_company.main import app'
python -m pytest -q apps/api/tests/test_native_task_text_delivery.py apps/api/tests/test_managed_artifacts.py apps/api/tests/test_knowledge_import_jobs.py apps/api/tests/test_task_work_reports.py apps/api/tests/test_work_outputs.py --junitxml=/tmp/native-after-sql.xml
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/native-after-pg.xml apps/api/tests/test_native_task_text_delivery.py docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py docs/acceptance/assets/task-continuation-20261207/native apps/api/tests/test_native_decisions.py apps/api/tests/test_task_native_execution.py apps/api/tests/test_task_document_returns.py
```

Compilation and API import exited 0. SQLite passed 38 cases. The restricted PostgreSQL rehearsal passed 49 cases. Both exited 0 with zero skips. The earlier baseline SQLite selection passed 43 cases. The initial mixed-database diagnostic had five fixture setup failures, detailed in its JSON record. The original fixtures and historical evidence are intact.

The completed child used one provider call and one settled reservation. Stored bytes, checksum, Task binding, approval by an independent reviewer and the explicit attachment replay matched. The unmarked fixture used the earlier system framing and withheld an inline envelope. The unavailable referenced final was neither offered nor attachable. A damaged persisted decision made the document, managed artifact and new imports unavailable.

Program acceptance, integrated CI and general-purpose Knowledge derivative authorization are tracked separately.

## RUN-06 gate rerun

The integration source `17aa8c96a501c427eb7f173260c91d23a5a868e5` includes the shared develop changes through `aca8ed9550636f12512473509ec49723809aafe1`. Its complete selector inventories are in `closure-sqlite.json` and `closure-postgres.json`. Both runs exited 0 with no skips. Database-specific canonical checks exclude pure parser fixtures from the real-service count. FND-02, RUN-05 and CTX-01 are accepted. Post-confirmation source eligibility at child dispatch still requires validation against the separate native lifecycle fix.

| Requirement | Executed selectors |
| --- | --- |
| New continuation and exact replay | `test_paused_before_first_send_resumes_once_and_stays_with_its_turn`, `test_same_attempt_lifecycle` |
| Scope, changed receipt, stale Task, price and revoked authority | `test_resume_quote_cannot_be_used_for_another_turn_or_workspace`, `test_worker_withholds_continuation_when_committed_boundary_is_invalid`, `test_stale_confirmation_never_relinks`, `test_price_change_after_pause_cannot_increase_reserved_allowance` |
| Unknown outcomes and bounded cumulative reservations | `test_resume_denies_revoked_or_indeterminate_parent`, `test_stop_boundary`, `test_resume_preserves_tool_receipt_and_historical_parent`, `test_credit_continuation_keeps_distinct_budget_unit` |
| Typed child result, current authority and document | `test_inline_task_child_delivery`, `test_document_projections_require_a_current_decision_receipt`, `test_unavailable_task_final_denies_preview_and_direct_creation` |

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_native_task_text_delivery.py apps/api/tests/test_document_reference_resolution.py apps/api/tests/test_native_continuations.py apps/api/tests/test_run_capabilities.py docs/acceptance/assets/task-continuation-20261207/native docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py --junitxml=/tmp/native-closure-sql.xml
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/native-closure-pg.xml apps/api/tests/test_native_task_text_delivery.py apps/api/tests/test_native_continuations.py apps/api/tests/test_run_capabilities.py docs/acceptance/assets/task-continuation-20261207/native docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py
```
