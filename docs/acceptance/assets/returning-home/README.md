# UX-06 returning Home

The [receipt](ux-06-results.json) records the source tree, checks and screenshot hashes. The read-only fixture previously routed a member to Reviews when the review queue was unavailable to their role. One model test failed before the role correction. The corrected frontend passed 142 tests and the production build.

Six real API browser cases passed with zero skipped. Each follows an assigned Task by keyboard, verifies the exact saved Task and returns to Home. A 503 on the resources read suppresses its counts while the separately loaded Task still opens. Refresh restores the actual count. A signed viewer sees recorded work and the available team state.

Build from `apps/web` with `npm test && npm run build`. From the repository root run `PYTHONPATH=apps/api:scripts:apps/api/tests python -m pytest -q docs/acceptance/assets/returning-home`. Images are paired by width and theme for the populated and failed-read states.
