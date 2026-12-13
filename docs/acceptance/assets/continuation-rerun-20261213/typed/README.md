# Typed final decision on a continued Task

Production source was `1af478f9cf10694eb26e4bd12640fff0fb11bb6a`. The test ran from `4c56b0bd6138fd817e754b3498c730ffc7aade9f`, tree `7d9efc162c45a46d1d2448d2664f828b053c20e8`. Both runs used synthetic provider output through the ordinary dispatcher.

| Engine | Passed | Failed | Skipped | Duration |
| --- | ---: | ---: | ---: | ---: |
| SQLite | 1 | 0 | 0 | 7.52 s |
| PostgreSQL with restricted API and model roles | 1 | 0 | 0 | 9.39 s |

The same-attempt child persisted a typed final decision with the correct Task version, Turn and child Run origin. Before the send, the public deliveries endpoint returned an empty list for the Task conversation, and the message endpoint rejected an additional message. A reference to an absent document resulted in a completed model call, a blocked result in Task detail, and a withheld response in the conversation. These checks cover receipt integrity and read-side handling. Delivery of a typed final with an available output reference remains open.

The current native profile starts a fresh conversation in `apps/api/agentic_company/task_native_admission.py:599`. Its checkpoint requires an unsent parent with an empty response and zero settlement at line 818. Mission outputs in conversation scope require an Assistant action receipt in `apps/api/agentic_company/work_outputs.py:140` and line 252. Document candidates also require the same conversation at line 331. Research candidates require a completed cited turn at line 350. The fresh Task conversation has a single turn and cannot provide a prior completed answer. A positive acceptance fixture needs a supported way to introduce an eligible output through the product.

Static review found a separate consistency gap. Task detail checks current output references in `apps/api/agentic_company/task_native_admission.py:513`. The Task delivery pin in `apps/api/agentic_company/mission_documents.py:210` checks the parsed decision kind. The document source eligibility check should use the same current reference validation. This test exercises the read path. It makes no claim about a successful document write for an unresolved reference.

Run from the repository root with API dependencies and the repository's disposable PostgreSQL fixture.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
suite=docs/acceptance/assets/continuation-rerun-20261213/typed/test_typed_final.py
python -m pytest -q --tb=short --junitxml=/tmp/r151-typed-s.xml "$suite"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/r151-typed-p.xml "$suite"
```
