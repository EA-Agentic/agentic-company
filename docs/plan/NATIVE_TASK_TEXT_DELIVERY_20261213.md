# Native Task text delivery — RUN-06 / #153

Source baseline: `8c10a6516663fae39c7d96c6207b4ca6e0638353`. Implementation only; independent acceptance NOT_RUN.

## Contract decision

A fresh one-call native text Task deliberately has no earlier output to reference. Do not manufacture a document ID/hash, broaden a private conversation to all Mission outputs, or accept an empty reference list in the existing referenced-final schema. A new exact reviewed Task prompt carries the immutable marker `Task inline text delivery contract v1 is enabled.`. For that profile the worker may accept a separate strict V1 final shape:

```json
{"schema_version":1,"kind":"final","text_deliverable":"The complete new text or Markdown content"}
```

The envelope prefix is the existing AGENTIC_COMPANY_DECISION_V1. The new form is mutually exclusive with summary/output_refs; text must be nonblank valid UTF-8, at most 10,000 characters, with the original 16,000-byte envelope/receipt bound. The canonical provider payload also reserves 1,024 bytes for the server-owned receipt origin so oversized input fails before settlement persistence. It is not a claim about a preexisting artifact. Only the exact immutable Task binding and current Turn permit it. The original prompt marker controls the system framing at send and reconstruction time. Already admitted unmarked roots and their children keep their original framing and parser; plain text delivery remains supported. No schema migration, new grants, provider capabilities or extra calls are required. Exact new-root admission checks the same framed messages and token-budget guard before committing the Run and reservation; resume retains its existing atomic framing check.

The server persists the full text as the existing Turn response and the immutable decision receipt, including the exact child Run/Task/Turn origin. Read projection returns text identity (SHA-256, UTF-8 byte length, recorded-native-Task-text verification) with no fabricated output refs. Explicit operator attachment creates the existing private/workspace document and independently reviewable artifact; its source manifest pins the decision digest and exact text identity in addition to the existing run, call, Task and checkpoint evidence. The active Task and delegation scope must still agree. Historical unrelated snapshot shapes remain unchanged. No model decision approves the document, completes QA or releases an effect.

The delivery collection recognizes only the exact native root/current child, Task, Mission, Turn, conversation and creator link for documents. It does not expose unrelated Mission outputs or loosen existing same-conversation reference constraints. Existing source and artifact reauthorization still apply. The model cannot reference an inline text object as though it were a persisted document; normal document identity exists only after the actual explicit attachment.

## Independent verification requirements (recorded, not executed)

- Use actual public Task quote/admit/pause/resume and synthetic provider boundary on SQLite and restricted PostgreSQL. Return the strict inline envelope after a proved-unsent parent. Verify one settled child send, unchanged Task attempt/version, exact preserved text bytes and decision origin, no artifact before attachment, positive Task/conversation projection, picker/preview, explicit document creation/replay, exact document hash and independent review. Verify its legitimate document reference appears in the Task and bound conversation delivery collections; no unrelated Mission/Task/private outputs are admitted.
- Reject mixed fields, empty/invalid/oversize text, inline output on generic conversations, unmarked historical Task roots, tampered marker/receipt/Turn, stale Task and delegation, foreign actor, and changed source/context. Preserve ordinary text, input-required, strict existing referenced-final, old prompt framing, cancellation, unknown outcomes and budget checks.
- Preserve the prior #153/#154 negative fixture, run the direct-POST withholding assertion even when the picker is empty, check both reference and inline document reauthorization, and review exact provenance through artifact bytes and independent review. Existing referenced-output finals still require 1–8 real current scoped outputs; the bounded text-only positive path is a distinct form, not a relaxation of that requirement.
- No acceptance changes, test-source changes, compile, tests, build, migration execution, provider call or deployment by the source owner. Do not activate supplemental programs or promote main.
