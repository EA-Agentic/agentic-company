# M3 workspace verification

[Source PR #259](https://github.com/EA-Agentic/company/pull/259) · [Hosted checks](https://github.com/EA-Agentic/company/pull/259/checks) · [Test index](assets/m3-3917e583/tests.json)

Tested checkout `3917e583194d869bbbfeb9a9f874065c5ada06f0`, tree `ac3dfa448f0cf24d12558d9753b7749e01043622`. The [web build and 142 Node tests](assets/m3-3917e583/web.txt) passed. Browser checks ran against that production build with intercepted API calls and synthetic data. Each matrix covers light and dark at 1366×768, 390×844 and 320×740. These are automated observations. Independent visual review and live delivery remain open.

| Card | Verified behavior | Evidence |
| --- | --- | --- |
| UX-17 | Manual work from an empty directory, rejected malformed preview, keyboard return, stale apply with no retry, exact second digest, disabled profile filter and viewer | [6 cases](assets/m3-3917e583/team.log) · [320 px](assets/m3-3917e583/team-320-dark.png) |
| UX-19 | Revision link, verified excerpt, focus return, failed import, conflict, stale quote, unavailable source and read-only views. 52 API cases passed. | [6 cases](assets/m3-3917e583/knowledge.json) · [390 px](assets/m3-3917e583/knowledge-390-light.png) |
| ORG-03 | Human discussion from Mission Task detail, unknown outcome and explicit retry, stale changes, isolation, withdrawn artifact, read-only view. 5 restricted PostgreSQL cases passed. | [6 cases](assets/m3-3917e583/report.json) · [390 px](assets/m3-3917e583/discussion-390-light.png) |
| E-IDN-04 | Seven SQLite and seven restricted PostgreSQL cases passed with signed synthetic OIDC identities. Queued service reads check membership, grant version, receiver and exact resource. A concurrent second redemption fails. | [Case IDs](assets/m3-3917e583/tests.json) |

An extra [archived Team check](assets/m3-3917e583/archive.py) exercised long mixed-direction names with otherwise writable capabilities. Run against the loopback SPA on port 5196 with PYTHONPATH=scripts and Chromium at /tmp/chromium. [All six passed](assets/m3-3917e583/archive.log).

The PostgreSQL run used a disposable local 17.12 server with the repository role rehearsal entry point and an embedded binary replacing Docker provisioning. The original command for the two suites in CI uses the checked-in rehearsal script. No selected local API cases failed or skipped. The service capability is process-local and limited to metadata reads. External credential exchange, live Keycloak and general worker execution remain outside these tests.

UX-18 started in a follow-up commit on the same branch. The direct configuration route exposes six keyboard destinations and respects archived and read-only access. The 24 intercepted Studio cases do not qualify a bounded live Agent test. UX-18 remains in progress.

The first [hosted run](https://github.com/EA-Agentic/company/actions/runs/50481198022) failed the existing assistant recovery focus assertion after the M3 browser checks. A follow-up moves conflict focus to the React layout effect after rendering. The original assertion remains in CI. GATE-03 also needs [GATE-02](gate-02.md). Use the [local acceptance handoff](../plan/GATE_02_LOCAL_CODEX.md) for that separate run.
