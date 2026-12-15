# Manual Task draft recovery

The production create route now keeps the unsent draft and its original request identity in the mounted, identity- and workspace-scoped editor while permission is unknown. The fields are absent from the DOM during that interval. Returning to the same authenticated identity with editor access restores the draft. A confirmed membership denial, role downgrade, different signed-in identity, navigation away from the editor, or an archived workspace discards its form state. Reloading the page discards tab-memory drafts.

A dropped acknowledgment leaves the attempted title, outcome and original request ID intact. The UI offers an explicit retry. The backend verifies the replay and returns the original Task. Capability refresh during a pending save also releases the stale UI lock, and an acknowledgment from the previous access generation cannot navigate away from the restored form.

## Evidence

Baseline `d0b4ae762ea574c090a5a1e2eab9636fd3971329` failed two cases in 30.84 seconds. The unchanged historical session selector expected its original title and received an empty string. In the authenticated test the API had already committed the Task; after the HTTP reply was dropped, session renewal also restored a blank form. The preliminary correction passed those cases, then a delayed-response case failed because the UI stayed busy after the user refreshed access.

Source `8f123503361d486bb15a4c8886c7e3aa2cf29d0e`, tree `4d68ef16cada1b0dfd14a9d6fd2d8a6ca7497a31`, passed all six browser cases in 82.20 seconds with zero failures and skips. The 141 web tests passed without skips and the TypeScript and Vite production build succeeded. [Case-level results](results.json).

| Case | Observation |
|---|---|
| Original narrow recovery selector | After the refused account mismatch, the original user recovered the exact draft. Modal keyboard containment and return focus passed. Zero writes and zero page errors. |
| Committed save with a dropped reply | A real OIDC app session was logged out. During a rejected attempt with another account the inputs stayed absent. The original owner signed back in, inspected the locked draft and retried with exactly the same ID and body. Exactly one Task existed. |
| Revoked editor | Removal of membership hid the editor. Regranting edit access opened an empty form. |
| Downgraded editor | A Viewer could not see the private draft. Restoring editor access opened an empty form. |
| New authenticated identity | A different editor opening the same workspace could not recover the previous user's draft. |
| Delayed first response | The app accepted the save before returning its response. During a refresh the original body stayed locked. Releasing the stale response did not navigate; explicit retry reused the original request and the API returned one persisted Task. |

The historical selector substitutes the capability and session reads. The other cases use the real FastAPI app, with either Local access or real application sessions issued by its OIDC callback using a fixture-signed identity. Browser traffic stays on loopback. For the authenticated write the harness supplies the configured fixture origin and intentionally drops only its first HTTP response after the real backend accepted it. This is a browser and authority recovery check, not an external identity-provider integration run.

## Reproduce

From the repository root, build the production bundle with `npm ci && npm run build` in apps/web. Install the API development dependencies, Playwright and its Chromium runtime. Use CHROME_EXECUTABLE for a compatible Chrome installation at a different path.

```sh
PYTHONPATH=apps/api:apps/api/tests:scripts python -m pytest -q docs/acceptance/assets/manual-task-recovery/test_browser.py
```

The production React browser CI job runs this selection. The original acceptance assertions and historical screenshots remain available.
