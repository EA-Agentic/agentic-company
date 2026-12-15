# Criterion evidence boundary

The Mission criterion ledger ties each verdict to a requirement, check, Task, current contract generation and authoritative evidence. A reviewer-approved functional criterion can set `test_revision_sha256` to the operator's test revision. The trusted receipt must match its current Task, execution, recipe and test generation, record executed passing tests, and carry a separate independent review. An unpinned functional criterion can record a receipt as reported. An incompatible test revision is rejected.

A local author reviewing their own output records a report. A current independent document decision can establish a pass. Revoked evidence becomes unknown and its original artifact metadata is withheld on read. A completed native model run is reportable only for its owning Task attempt. An ordinary conversation requires a currently readable explicit Task document binding. Reports and static checks do not certify functional execution.

Reproduce from the tested source with the repository API development dependencies. The PostgreSQL command creates and removes a disposable instance, upgrades it, provisions restricted process roles and runs the same criterion file. The signed functional fixture uses the database owner to provision the simulated worktree and trusted receipt and to change the test revision. The contract, functional review and evidence API assertions use the restricted API role. Provider replies, runner signatures and OIDC identity use synthetic fixtures.

```bash
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_criterion_evidence_boundary.py apps/api/tests/test_functional_dependency_acceptance.py apps/api/tests/test_contract_execution_cap.py apps/api/tests/test_task_qa_gate.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/criterion-postgres.xml apps/api/tests/test_criterion_evidence_boundary.py
```

[Machine-readable results and earlier failures](results.json)

## Revalidation after the repository transfer

Source `ab616c177d8cc0a1d679de9d1c5df423a855262b`, tree `32ff6da7d05d8d1bcd5477fd38caa927ac2abbd3`. The updated integration retained the criterion evidence documentation in the canonical Company README. All 27 SQLite API, QA and Mission approval cases passed with zero skipped. The six restricted PostgreSQL cases also passed with zero skips, including genuine signed Task QA and revised test identity checks.
