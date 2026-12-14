# Native classified MCP read

At `e456c2c398ff8594922404fba043446e9522e288` (tree `7085b64163bef29deb77f82532152cf7022ad2df`), eight SQLite API cases passed, zero skipped, in 46.80 seconds. The tests used synthetic model and MCP responses; the existing registry fixture also used a loopback HTTP server.

The API registered the server, discovered its schema, refused a grant before operator classification, confirmed the pinned grant and admitted a native conversation Run. One model/tool/model turn produced exactly one scoped receipt with a verified digest and spent one grant call. Changing the catalog stopped dispatch before the remote read. Oversized output and uncertain read timeout stopped continuation without a second model call or a successful tool receipt. The worker did not replay the read on a second tick.

The first negative-case fixture incorrectly expected the accounting state of an already-billed provider response to be blocked. Three such assertions failed and one case passed. The corrected cases separately assert settled accounting, the persisted continuation blocker, absence of response text and output receipt, and actual dispatch counts.

Run:

```sh
AGENTIC_COMPANY_DB_BOOTSTRAP=true PYTHONPATH=apps/api:scripts:apps/api/tests python -m pytest -q apps/api/tests/test_mcp_read_invocation.py apps/api/tests/test_mcp_registry.py
```

This evidence is scoped to the original TOOL-04 contract. Final acceptance also needs its documentation and native research/document compatibility gates.
