# Integration contracts (proposed)

These are contract requirements, not published APIs or verified protocol compliance. Freeze exact schemas and versions in dependency-ready packets; preserve existing native routes and IDs.

| Contract | Minimum fields and semantics | Owner / failure |
|---|---|---|
| API and SDK | Major/minor version, capability discovery, request and correlation ID, idempotency key, typed resource ID and revision, bounded payload, deadline, explicit error taxonomy | Resource owner; unsupported major fails explicitly; SDK cannot bypass server authorization |
| Events | Event ID, source, type/version, tenant/workspace scope, resource ID/revision, occurrence and recorded time, correlation/causation, payload digest | Producer owns record; outbox/inbox dedupe; ordering per aggregate where needed; consumers reauthorize |
| Identity | Trusted issuer, audience, stable subject, service/actor/delegation identities, scope, expiry and verified claims | IdP authentication plus native grant owner; no untrusted identity headers or prompt-derived grants |
| Authorization | Subject/action/resource/context, trusted attributes, exact revision and policy/data version, decision ID, reason, expiry and known obligations | Local PEP checks live native constraints and required PDP; stale/unknown/unavailable denies protected work |
| Gateway | Endpoint/route/profile revision, model/tool ID, scoped caller, attempt, deadlines, request/receipt IDs, observed usage, response digest, explicit completed/failed/unknown | Gateway transport evidence only; native reservation and task authority retained |
| Context | Source and revision references, scope, purpose, retrieval policy, result/provenance manifest, token budget, retention/forget marker | Context owner and origin grant checks; no cross-tenant recall, recheck at consumption |
| Model lifecycle | Dataset/artifact digests, job/profile revision, limits, rights record, metrics/provenance, state and approval | Model Engine and scheduler; versioned artifact promotion, isolate execution and quota |
| Telemetry | OpenTelemetry-compatible trace/span correlation, service version, scoped resource IDs, redaction/retention, separately linked receipt | Each service; metrics/logs not proof of action or approval |
| Configuration/GitOps | Reviewed immutable config revision, schema and compatible profile, secret references only, exact activation and rollback record | Owner; fail closed on invalid or unsupported configuration, no automatic profile downgrade |

Use OpenAPI, OAuth/OIDC, MCP/A2A and AuthZEN-shaped decisions where applicable, only claim conformance after version-pinned checks. Prefer existing providers/SDKs and libraries. SDKs preserve identity, deadlines, errors and retries; no shared writable tables or implicit credentials.

## Lifecycle and failure semantics

<img src="assets/timeout.svg" width="100%" alt="01 — Record the request — Keep the operation ID and revision. 02 — Mark the result unknown — A timeout cannot confirm failure. 03 — Check the destination — Reconcile the effect before a retry." />

Distinguish admission, delivery, external effect and evidence. At-least-once delivery with durable dedupe is not exactly-once effect. Use transactional native fences and correlation; never blindly retry ambiguous effects; reauthorize delayed or resumed work. Protect sensitive payloads, rotate references via approved secret systems, and never embed secrets in Git or prompts.

## Compatibility

Publish supported product/adapter/profile combinations with exact versions and schema ranges, conformance evidence and deprecation notice. Additive fields remain optional unless major version changes; unknown mandatory obligations fail closed. Verify upgrade, downgrade only where explicitly supported, old/new mixed-version behavior, auth, cancellation, revocation and recovery. No shared global release requirement. A breaking change needs a documented migration/rollback and owner review.
