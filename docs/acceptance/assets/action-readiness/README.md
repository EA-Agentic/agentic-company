# Readiness expiration on arrival

Tested commit `ce9d716d9c83b7e2e8cfe7a05a8a3dfb6d0a28b2`, tree `e4be30b7530ce52b39fc43eb1c6ffcaa963c6df9`.

The production browser build ran against an isolated SQLite API. The browser intercepted only the two server timestamps on the first readiness response. Both an elapsed interval and a malformed expiry must show a stable stale state. Explicit refresh must make exactly one additional request and restore current readiness.

Before the fix, the elapsed case timed out waiting for the stale message (1 failed in 16.14s, stopped at first failure). After the fix, both browser scenarios and the 38 API readiness cases passed together (40 passed, zero skipped, 141.60s). All 141 frontend tests passed and the production build succeeded. This result covers the expiry defect within UX-09.

With the repository's web and browser-test dependencies installed, build the web application and run from the repository root:

```sh
(cd apps/web && npm test && npm run build)
AGENTIC_COMPANY_DB_BOOTSTRAP=true PYTHONPATH=apps/api:scripts:apps/api/tests python -m pytest -q docs/acceptance/assets/action-readiness/test_expiry.py apps/api/tests/test_action_readiness.py
```

## Scoped browser acceptance

The [UX-09 receipt](acceptance-ux-09.json) records the exact source, tree, case names and capture hashes. All 47 API and browser cases passed, with zero skipped. All 141 frontend tests passed and the production build succeeded. API cases cover stale prices, revoked grants, archived workspaces, unsupported actions and withheld private detail. The model was never contacted.

A signed editor refreshed manual Task readiness with Enter and retained keyboard focus. A signed viewer received only the role-denial reason in the Agent configuration panel. Both journeys ran at 320px, 390px and 1366px in light and dark themes. A separate case delayed an actual ready response from one workspace, navigated to a second workspace where the same principal was a viewer, and released the response. The second workspace retained its denied state.

Before the focus fix the 320px light case failed the focus assertion after a successful refresh (one failure, five deselected). Both the pre-existing expiry failures and the earlier 40-case follow-up above remain part of the record.

## Revalidation after the repository transfer

Source `a3678cfb64144a2550d5c60e662ae73a59d7584a`, tree `57c4a5229749ff14c4e386d4f2e19ad2a0fb087c`, integrated develop `8cebfed520b633c119703d9b2159caa17dcb79c8`. The built browser and API readiness suite passed 47 cases with zero skips in 65.09 seconds. The production build and all 142 frontend tests also passed.
