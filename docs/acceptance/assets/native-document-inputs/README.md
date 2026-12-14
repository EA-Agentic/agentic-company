# Native document inputs and concurrent contract changes

[Recorded checks](checks.json) identify each tested source commit, tree, selector, database and outcome. Runs used synthetic Tasks, documents and provider responses. The migration and restore tests own disposable databases. Application traffic uses the API role and native dispatch uses the model worker role.

A source Task publishes its answer. A different Mission approves its exact artifact or imported Knowledge revision as a declared input. A native Task under that second contract can consume the authorized source. The quote binds an opaque SHA-256 digest of its origin inventory. Document identifiers and raw source bytes stay out of the stored proof. Dispatch and publication check current eligibility. A changed Project boundary, a removed origin, a corrupt decision or a withdrawn upstream artifact blocks outdated use. A withdrawal after a provider call preserves its settlement and suppresses publication. A stale continuation confirmation cannot relink the Turn or reserve funds.

Migration 0146 supports single-call, undelegated native text origins with a first conversation message, empty prompt Skills, no attached images, no Project scope, no selected references, no tool grants and no resumed origin Run. Structured text and legacy plain responses are covered. A declared artifact or Knowledge source behind the producing contract stays subject to its own live source policy. Nested document ancestry and other unsupported origin shapes return an explicit quote blocker on restricted PostgreSQL. Rechecking a stored proof also rejects a missing source document, even if its underlying artifact still exists. Capturing a new eligible state requires a fresh quote. The model worker receives a run-scoped boolean. The API can compute the verification digest. No external authority service or extra credential is involved.

Before the fix, the regression fixture from `45db9cab` passed both SQLite cases and returned HTTP 409 at the consumer quote on both restricted PostgreSQL cases. At `6a1260d0` the bounded document and migration cases passed 10/10 SQLite and 11/11 PostgreSQL. The PostgreSQL selection also restored an existing 0141 continuation on the migrated schema. At `5c63d333` the post-pause source withdrawal passed on each engine. Two superseded mixed-source local runs were interrupted and excluded from this evidence. Production and live model calls were outside these checks.

To repeat the bounded source checks from the root of `6a1260d0`:

```bash
export PYTHONPATH=apps/api:scripts:apps/api/tests
cases=(apps/api/tests/test_native_document_proof_migration.py apps/api/tests/test_native_document_input.py)
python -m pytest -q --tb=short "${cases[@]}"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-origin.xml "${cases[@]}" apps/api/tests/test_native_continuation_migration.py::test_0141_upgrade_restore_and_guard
```

At `5c63d333`, run the same SQLite and PostgreSQL test commands with the single selector `apps/api/tests/test_native_document_input.py::test_cross_mission_document_input_keeps_its_live_origin[inline-while-paused-declared-input]`.

## Competing amendments

Before the SQLite correction, two distinct updates against the same parent could both observe the same expected revision and collide at the unique constraint. The API now serializes contract creation and coverage writes with archive and membership changes. The first request returns 201 and the second returns 409. An active Task keeps its approved binding. The fixture synchronizes the two insert attempts with a bounded wait.

Run each revision from a clean checkout. Set `harness` to this evidence directory. The diagnostic harness is test-only and does not change application code.

```bash
export PYTHONPATH="$harness:apps/api:scripts:apps/api/tests"
python -m pytest -q --tb=short -p contract_contention apps/api/tests/test_contract_drift.py::test_concurrent_contract_change_and_stale_admission_cannot_expand_active_scope
```

The same harness and selector failed once at `933e0aa6` and passed once at `42b53270`. The JSON report omits synthetic bound SQL parameters.

On candidate `7462c696c196de1b6b1fbfcd6811cae2972ab4da` the hosted recovery job 151445370040 failed at role provisioning during restore. The restore uses `pg_restore --no-acl`, which reinstates PUBLIC EXECUTE on new functions. The grant script now revokes PUBLIC on both document proof functions before applying scoped grants. Full restore and role verification exercise the repaired boundary.

At `20024760ba999b62bdbfafa7b584f88392116406` real restore succeeded. The full API job 151448579416 reported 1,281 passed, four failed and 181 skipped. Its role cursor did not model the new scoped function permissions, and the historical 0143 fixture selected a column first added in 0146. The bounded fixes select the historical fields actually used and exercise both missing and excessive proof privileges. Runtime migration, role verification and recovery assertions are retained.
