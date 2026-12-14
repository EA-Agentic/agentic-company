# Scoped navigation and touch command access

Source `d60ed72f4b0d46da0cd97117625f544f8ad1427c`, based on develop
`2ed31b0d9dd0d9a47ab6dd4b58aa8547e89a2eb5`. The built frontend ran
against a disposable SQLite API on an ephemeral loopback port.

Before the change the 320px touch entry was unavailable. The browser timed
out after 30 seconds looking for the visible command button. An earlier
combined test run also hit a pytest module-name collision before executing
any cases. The new selector file has a unique name.

| Check | Result |
| --- | --- |
| Frontend unit tests and production build | 140 passed, zero failed or skipped; build exited 0 |
| Navigation on 320px, 390px and 1366px, in light and dark system themes | 6 passed |
| Routine-attention regressions on the shared loopback harness | 2 passed |
| Combined real API/browser invocation | 8 passed in 83.57s; zero failed or skipped |

The navigation cases exercise all seven area links, native new tabs,
keydown navigation, Escape focus restoration, direct Task links, reload,
Back, malformed URLs and denial of a foreign Workspace Task. Browser
system color scheme was varied per case. The API used Local operator access.
Managed-user and archived-Workspace acceptance remain separate.

From a checkout with the API test dependencies, Playwright, Chrome at
`/usr/bin/google-chrome`, and the repository frontend toolchain:

```sh
(cd apps/web && npm ci && npm test && npm run build)
AGENTIC_COMPANY_DB_BOOTSTRAP=true PYTHONPATH=apps/api:scripts:apps/api/tests \
  python -m pytest -q docs/acceptance/assets/operator-navigation/test_shell_navigation.py \
  docs/acceptance/assets/routine-attention/browser.py
```
