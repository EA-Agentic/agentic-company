# Task delivery, dispatch and QA validation

Source commit `9faf467810baae1655f67294da90b1adda47ac4a`, tree `031636f7ad6d4a17d1c1aba97288d44f1dcc2d30`. Both runs used isolated synthetic inputs. The document provider was injected. The QA runner executed selected tests in Docker.

| Execution | Passed | Failed | Skipped | Reproduction command and full selection |
| --- | ---: | ---: | ---: | --- |
| SQLite API | 117 | 0 | 0 | [SQLite report](assets/delivery-closure-20261214/sqlite.json) |
| PostgreSQL with restricted database roles and Docker | 31 | 0 | 0 | [PostgreSQL report](assets/delivery-closure-20261214/postgres.json) |

The PostgreSQL rehearsal migrates a fresh database and applies `scripts/db_role_grants.sql`. It provides separate API and dispatcher credentials. Test setup and some simulated background work use the fixture owner. The QA runner used image `sha256:518b454ba6602ca84cfb43eff115c6299968dc1f1feb3ff3a917fdd8e948ee75`. These counts include controls and negative assertions. The two domain cases deliberately produced one successful and one failing functional QA result. Each test passed its expected assertions.

## DEL-06 acceptance

| Criterion or failure | Executed selector in the reports |
| --- | --- |
| Approved edit, artifact checksum, selected test manifest, signed receipt, independent review and truthful delivery status | Both parameters of `test_shared_runner_qa_in_two_domains` |
| Missing trusted runner/recipe and static QA alone | Both domain tests check the pre-recipe and pre-run blocker. `test_static_failure_cannot_be_mislabeled_as_functional_qa` covers static failure. |
| No tests collected | `test_zero_collected_test_harness_error_is_blocked_not_failed` |
| Wrong artifact, test manifest, signer or lease | `test_operator_recipe_pin_cannot_be_substituted_by_signed_claim`, `test_tampered_signer_blocked_and_no_receipt_mutated`, `test_foreign_or_expired_lease_refused` and the bound-field cases in the full SQLite selection |
| Source changes invalidate QA | `test_changed_source_after_claim_blocks_old_receipt`, `test_authority_changed_blocks_even_correct_original_receipt` and the functional-dependency audience cases |
| A passing QA run confers no release or completion | Both domain cases and `test_verified_pass_is_review_ready_never_done_or_released` |

This validation changes tests and evidence. It requires no application or migration change. Historical receipts remain in the ledger.

## Partial gates

**DEL-02.** A Task-native document fixture and a distinct authenticated reviewer exercised exact bytes, independent review, a second immutable artifact revision and continued access to the first reviewed revision. The download checks include the governed response headers. Current browser rendering, post-confirmation authority at the provider boundary and the derived Knowledge path require their own evidence.

**DEL-04.** The bounded local advisory wave rejects stale plan/hash, incapable specialist and unmet prerequisites before any leaf intent exists. Concurrent requests and later replay converge on two durable dispatches. A restricted dispatcher starts each exactly once. The dependent Task waits. Typed native successor execution, resource locks and OIDC wave admission remain open.

## Integrated recheck

After integrating develop through `66be6a7bfdc0a5984800cbfb922c23f7b5197334`, all four selected PostgreSQL/Docker cases passed at `2e73395ed3c5b167e7f32bb25c82533e9946f43f`. They comprise the reviewed document revision, the reviewed advisory wave and both functional QA domains. There were zero skips or failures. The same rehearsal command applies with those three test files selected. The two origin/upgrade tests in the separate PR #165 also passed with zero skips on restricted PostgreSQL at `e68032f160270744f00fc638940527e036e06f51`.

The production frontend build passed. Its index digest was `8e36957122b2e24641e8c6bd74059feab509a300cb97b6556aaa006ba964cf62`. The original four browser cases passed. At `6143df88f5a7647e4f0fefc58a8e489bc0529f70` the expanded four cases also checked that markup remains literal text in both source inspection and inspected document returns. The test used intercepted API responses. See the [browser and viewport results](assets/delivery-closure-20261214/browser.json). The initial browser command used an API-only interpreter without Playwright and ran zero cases. Repeating with the installed browser-test interpreter completed the checks.

```sh
npm --prefix apps/web run build
python3 scripts/smoke_task_document_browser.py --dist apps/web/dist --chrome "$CHROMIUM_PATH" --output /tmp/delivery-browser
```
