# UX-07 private request recovery

Source and artifact digests, browser cases and viewport data are in [the receipt](ux-07-results.json). The original signed session test lost the editor's draft after reauthentication: seven cases passed and one failed in 76.54s. At the corrected source all 11 browser cases passed, with zero skipped. The frontend passed all 141 tests and built successfully.

The six pictures show the same request after returning from Team. Separate cases use the actual API to persist attachments, interrupt file upload, lose a successful reply, and verify exact request, conversation, message and artifact identities on retry. Another case delivers a response after switching workspaces. Authentication checks use signed disposable tokens for the same, different and downgraded users. Clipboard verification runs real Chrome clipboard input at two widths.

Build with `npm test && npm run build` from `apps/web`. From the repository root, run:

```sh
AGENTIC_COMPANY_DB_BOOTSTRAP=true PYTHONPATH=apps/api:scripts:apps/api/tests python -m pytest -q docs/acceptance/assets/composer-detour
```
