# Private memory proposal decisions

The exact tested source and individual cases are in [the receipt](acceptance-ctx-03.json). All 13 SQLite API cases passed, with zero skipped. Model replies came from a deterministic transport. Scope cases used locally signed identities.

| Requirement | Evidence |
| --- | --- |
| Accept and edit | Each creates one normal private record. Only explicit selection returns the exact reviewed text in context preview. The confidence remains model-suggested. |
| Reject, duplicates and incompatible decisions | Rejection creates no record. Exact source and decision replays preserve identity. An altered request or second decision conflicts. |
| Sharing and ownership | Missing sharing confirmation is rejected. Signed cross-owner and cross-workspace reads and writes follow the existing record and preview permissions. |
| Withdrawn source and conflicting existing content | After real Knowledge deletion, the pending excerpt is hidden, acceptance is refused and the earlier owner-authored fact retains its original content. |
| Forgetting | The old selected claim is refused and decision replay exposes no content. Replaying a forgotten extractive summary confirmation or trying to revise the forgotten record cannot restore it. |

Run from the repository root with API test dependencies installed:

```sh
AGENTIC_COMPANY_DB_BOOTSTRAP=true PYTHONPATH=apps/api:scripts:apps/api/tests python -m pytest -q apps/api/tests/test_memory_proposal_review.py apps/api/tests/test_memory_records.py apps/api/tests/test_context_preview.py
```

This covers the original CTX-03 proposal contract. It introduces no schema change and does not activate the supplemental memory program.

## Revalidation after the repository transfer

Source `2c7e11ec9cb86f5a001f17e2ff20b537dce81838`, tree `38de5c7d0e8556ca86a296e24e128a79821beb9d`, integrated develop `8cebfed520b633c119703d9b2159caa17dcb79c8`. The three documented SQLite API suites passed 13 cases with zero skips in 30.48 seconds.
