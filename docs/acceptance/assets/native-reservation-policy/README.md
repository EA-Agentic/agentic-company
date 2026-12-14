# Native reservation limits

A reviewed Mission revision may limit each reservation made by one of its native text Tasks. The currency and maximum amount must match the current live quote. Reserving on the same Task attempt remains conditional on all native policy, funds and replay checks. This field grants no tools. The Task worker verifies the already confirmed currency, exact reservation, tool-free Run and current approved revision on dispatch. The approval workflow keeps existing historical revisions attributable.

The [integrated results](integrated.json) record exact-source checks for the native profile. On `8ba6cbae8b26c72bffea19d036f8c3b2d89a429e`, all four currency cases passed under SQLite, both scoped authorization/Task binding checks passed, and all 36 selected PostgreSQL plus privilege-policy tests passed. The PostgreSQL suite includes simulated privilege denial tests and genuine restricted-role Task execution. No selectors were skipped in these three runs. The production React build and real-API browser checks passed at 390 × 844 and 1280 × 844.

Earlier integrated source `ef98b97548ca78d2f98c67a7d12c8fc8b8210378` also ran the combined reservation, contract drift, document source and clarification suites. SQLite passed 22 and skipped the PostgreSQL-only worker privilege check. PostgreSQL passed 23 with zero skips. Earlier [source-pinned budget results](results.json) are preserved.

Reproduce from the tested source, using the repository's API test environment, Node 24, PostgreSQL fixture prerequisites and Chrome/Playwright:

```bash
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_contract_execution_cap.py
python -m pytest -q apps/api/tests/test_mission_contract_clarification.py apps/api/tests/test_mission_contract_approval.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/native-cap.xml apps/api/tests/test_contract_execution_cap.py apps/api/tests/test_database_process_role.py apps/api/tests/test_knowledge_origin_migration.py
(cd apps/web && npm ci && npm run build)
python docs/acceptance/assets/native-reservation-policy/browser.py
```

A-05 remains in progress. The limit applies per native Task reservation. It does not administer a shared Mission spending ledger, add tool use or change the approval contracts of advisory workers or external execution systems. More complex document origins that cannot be reauthorized by the restricted PostgreSQL proof are blocked at quote. See [document origin evidence](../native-document-inputs/README.md).
