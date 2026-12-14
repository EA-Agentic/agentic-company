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
