# Scoped audit export pagination

The API and frontend changes are in `dc9977a5`; the browser harness includes
`52c06483`. This gate covers user-requested downloads and redacted sink pages.

| Execution | Result |
| --- | --- |
| SQLite API audit tests | 5 passed, 51 deselected, 43.48s |
| PostgreSQL 17 migration to head, API process role, paged export and audit outage | 1 passed, 5.70s |
| Built frontend with disposable SQLite and a signed synthetic OIDC administrator | 1 passed, 5.92s |
| Frontend unit tests and production build | 140 passed, zero failed or skipped; build succeeded |

The browser downloaded 500 records followed by two older records with no
duplicate IDs. SQLite and PostgreSQL rejected a cursor outside the current
workspace or action. Repeat requests retained the same event identities.
Receipt storage and automated delivery remain separate OPS-10 requirements.

The initial browser harness used an incorrect model import. After correcting
it, the OIDC API correctly rejected the test harness's unregistered SPA
route. The final harness serves static assets separately and sends every API
request through the application's normal security middleware.

```sh
(cd apps/web && npm ci && npm run build)
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_security.py -k audit
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/audit-check.xml docs/acceptance/assets/audit-export/test_restricted_export.py
python -m pytest -q docs/acceptance/assets/audit-export/test_audit_download.py
```
