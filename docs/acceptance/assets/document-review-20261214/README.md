# Document revision and independent review boundary

At `dc794b945c89c76b9b191e55f680c83c4d37c483`, the seven selectors in [SQLite](sqlite.json) and [restricted PostgreSQL](restricted_postgres.json) passed without errors or skips. The explicit OIDC path verifies signed clients, server-side membership and the masked external issuer using local test keys. Fixture setup and migrations use the test database owner. The review requests use the API login. No external provider or production service is involved.

| Acceptance boundary | Reproduction |
| --- | --- |
| Concurrent revision 3 cannot inherit the acceptance of revision 2 | Two identical accept POSTs race an actual create of revision 3. Both document revisions have the same artifact hash and different artifact IDs. The new revision has zero decisions. |
| Duplicate, stale or changed decision | Concurrent identical request-changes and accept submissions return their respective durable receipt. Changed payload, stale hash/revision/review-version and receipt replay on the other output yield conflicts. |
| Durable feedback for exact revision | Reading revision 2 after the race returns both original request-changes feedback and the acceptance, in order, attributed to the independent reviewer. |
| Revoked, private, foreign or self-review | Changing the reviewer to viewer prevents replay. The actual private output and a real second Workspace scoped to the same reviewer deny review. The signed return test denies author acceptance of their own output. |
| No release or QA elevation | The reviewed deliverable reports `release_ready: false`; the original signed review/return scenarios retain their separate evidence types and history. |

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_document_review_races.py apps/api/tests/test_task_document_returns.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-review.xml apps/api/tests/test_document_review_races.py apps/api/tests/test_task_document_returns.py
```

All inputs are synthetic. This test and evidence change needs no migration or schema grant. Acceptance depends on the integrated DEL-02 verdict.

At `3fe1bbb0423da2518de897d4001f793dca6b2850`, the same seven selectors additionally asserted an exact `document_revision` decision and exact accepted digest in the actual deliveries projection. [SQLite](projection/sqlite.json) and [restricted PostgreSQL](projection/restricted_postgres.json) each passed all seven, with zero skips, failures or errors. The review does not grant release authority. This change depends on #183 merging first.
