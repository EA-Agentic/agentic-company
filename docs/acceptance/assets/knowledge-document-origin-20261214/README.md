# Imported Knowledge origin verification

Migration 0144 adds a read-only projection of Workspace and Knowledge revision identifiers. Existing and future document-backed imports match through the immutable artifact link. No source bytes or document identifiers are exposed through this view. The model worker retains its existing content permissions. A named reader with live document authority can inspect a derived revision. A worker without document authority or a workspace-only search cannot use that derivative.

The integration commit `fc47774614f0d315d577b585f70f752e1c0604be` passed 41 SQLite cases and two PostgreSQL cases. The final explicit revision replay check at `de8145972947518d12211b8274b9eb5ec6ea0289` passed both focused cases on both engines. All runs exited 0 with zero failures and skips. The JSON file records each selected case. The migration test seeds a pre-0144 document-backed revision and an ordinary artifact-backed revision with identical content, then upgrades, downgrades and upgrades again. Both retain their exact recorded digests. The view selects only the document-backed revision. Migration runs use a disposable schema owner. Application checks use the API and restricted model role.

From the repository root with API test dependencies installed:

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_knowledge_document_origins.py apps/api/tests/test_knowledge_origin_migration.py apps/api/tests/test_knowledge_search.py apps/api/tests/test_knowledge_improvements.py apps/api/tests/test_managed_artifacts.py apps/api/tests/test_knowledge_import_jobs.py
python -m pytest -q apps/api/tests/test_knowledge_document_origins.py apps/api/tests/test_knowledge_origin_migration.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/origin-evidence.xml apps/api/tests/test_knowledge_document_origins.py apps/api/tests/test_knowledge_origin_migration.py
```

The integration fixture uses a synthetic provider result and a real private Task admission. It covers permitted reads, the restricted reader, withdrawn document authority, direct revision access, exports, exact and fallback search, citations and idempotent access. Fresh model inference, production environments and installation-wide product acceptance are outside this evidence.
