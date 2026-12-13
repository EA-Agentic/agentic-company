# Native delivery and contract consistency — source handoff

Baseline `0e0b29bbe31ff0f590621b1db843fe33d476d5ea` (merged PR #151). Source correction for #154 and the additional #145 format contradiction. No acceptance or supplemental Memory/Redesign activation.

## #154 — one current output-eligibility fence

The previous Task status and conversation read projection withheld a final whose referenced output was unavailable, but the document picker, preview, creation and later read paths used a context snapshot that did not resolve the decision's output references. The shared document context snapshot now parses the exact persisted decision, rejects an input question or invalid/unavailable final, and resolves current references before computing the existing source manifest. No new fields are added to existing snapshot bytes. All picker, preview, direct POST and historical document/artifact reads reuse the fence. Scope, settled budget, Task attempt/contract, independent review and existing document provenance remain required.

Native decision resolution now selects only requested output identities through the existing scoped candidate and projection functions rather than scanning unrelated pages. Existing list pagination is unchanged. Current content hashes, availability and verification are still mandatory. Transitive document dependencies are bounded to eight nested resolution levels and 64 reference visits per top-level resolution; circular dependencies fail closed. These bounds are not new execution authority.

## #145 — explicit exclusive format contradiction

Before approval or Task binding, reject contradictory mandatory exclusive final delivery formats (including the reported PDF/CSV pair) using a bounded controlled-language grammar. Identical formats/aliases remain consistent. Existing count/range and DAG checks are preserved. Conditional, alternative, unrelated or ambiguous prose is not inferred to be a contradiction. This is not a general language theorem prover. The broader A-04 requirement still needs reviewed clarification and evidence for unsupported prose.

## Independent Codex checks

- Re-run the exact previously failing selector in `docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py` on SQLite and restricted PostgreSQL. Assert that the withheld result is absent from sources; direct POST using its actual raw response digest and exact Task version also returns 409 and inserts neither document nor artifact. Check preview, replay, artifact download, review and previously persisted invalid document handling. Check legitimate existing referenced outputs, owner/project/mission/task boundaries, changed hash, revoked source, invalid decision, input question, dependency chains, circular references and the total reference/depth limits. Do not change historical snapshot shape or acceptance evidence.
- Re-run the exact contradictory-format selector in `docs/acceptance/assets/continuation-rerun-20261213/test_contradictory_format.py`, count/range and dependency tests on both engines. Add same-format aliases, nonexclusive/optional requirements, different output scope, stale successor, contradictory prior pins and no mutation on denial. Preserve previous failures. No general A-04 acceptance from a narrow grammar alone.
- #153 now has a separate source implementation in [the native Task text delivery contract](NATIVE_TASK_TEXT_DELIVERY_20261213.md). A fresh text-only Task has no prior referenced output; the positive path is its own typed exact text, explicit attachment and independent review. The strict existing-output reference schema is unchanged.
- Run the original required gates and all relevant existing native decision, delivery and work-output regressions, with exact source-bound receipts. No test, build, compiler, migration, provider call or deployment by the development owner.
