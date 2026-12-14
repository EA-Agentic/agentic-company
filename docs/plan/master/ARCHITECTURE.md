# Agentic Application Platform and Studio architecture

> **Product direction update — 2026-12-14:** Read [Workrooms and capability composition](WORKROOMS.md) before interpreting P09–P11. Workrooms are composed experiences; reusable domain modules own capabilities. The original App/Studio package descriptions and machine catalog below remain the baseline until scoped contract reconciliation; do not activate conflicting packets. No gate, dependency, runtime or acceptance is changed by this documentation update.

Proposed target architecture for MASTER-P09–P11, with the native runtime, memory, workflow, Workbench, routing, identity and design dependencies in MASTER-P00–P08. Read [the master roadmap](ROADMAP.md), [native architecture](../ARCHITECTURE.md), [native contracts](../CONTRACTS.md) and [decisions](../DECISIONS.md). These are implementation requirements and architectural defaults, not currently supported routes or deployed services.

## Governance refinement

The [centralized policy and access management direction](GOVERNANCE.md) defines native enforcement, optional external policy decisions, versioned policy administration and reusable adapters. External allow cannot override native authority; no new dependency is required for the native profile. Read before P09–P11 reconciliation.

## 1. Product and ownership model

Agentic Company becomes a shared native Agentic Operating Platform that can power independently developed domain products. A Studio is an installable product using a versioned App definition plus optional domain backend and specialized UI. A Team/Blueprint template remains a native configuration resource; it is not by itself a complete Studio. Distinguish application registration, installation, runtime execution and deployment.

```mermaid
flowchart TD
    W[WebOps Studio] --> SDK[Versioned App SDK and API]
    A[Android Engineering Studio] --> SDK
    C[Creative Studio] --> SDK
    O[CloudOps / DataOps / Commerce] --> SDK
    F[Shared Studio Framework and Builder] --> W
    F --> A
    F --> C
    F --> O
    SDK --> AP[App Registry / Install Planner / App Identity / Events]
    AP --> CORE[Agentic Company Core]
    CORE --> RUN[Native Harness and Orchestration]
    CORE --> MEM[Native Memory and Knowledge]
    CORE --> FLOW[Workflow / Model Routing / Evaluation / GitOps]
    CORE --> SEC[Identity / Policy / Budget / Evidence]
    RUN --> EXEC[Scoped MCP / Sandbox / Browser / Workers]
    EXEC --> DOMAIN[Approved domain APIs and adapters]
    CORE --> DB[(Authoritative Core data)]
```

| Owner | Owns | Does not own |
| --- | --- | --- |
| Native Core | Workspace, Project, Agent, Task, Mission, Run, memory/Knowledge, approved workflow, tool/grant, model/budget, artifact/review, config versions, audit | All domain-specific website, Android, commerce and cloud data or Studio presentation |
| Application Platform | App definition/version, installation and resource bindings, preview/apply lifecycle, SDK/API, App identity and scoped events | Separate execution engine, second authorization system, implicit App-level admin |
| Studio Framework | Shared UI, auth client, safe dashboard/report renderer, approved component registry, declarative Studio definitions and authoring | Authoritative native work/permission state or arbitrary code execution from configuration |
| Specialized Studio | Domain entities, domain integration adapters, custom workflows/templates, domain-specific views/reports, optional domain backend and storage | Duplicated Agent runtime, independent Core identity/budget, direct Core database access or bypass of approval |
| External services | Actual domain data/effects and transport or inference/compute | Native work completion and review authority |

The initial implementation uses the existing FastAPI/React/TypeScript, PostgreSQL/SQLite and explicit workers. Prefer typed REST API, existing authorized streams, durable events/outbox and bounded callbacks before new infrastructure. Use the existing Keycloak/OIDC-compatible path where deployed. An independently deployed Studio can use React or compatible framework and a small backend only if it owns actual domain data/credentials/integration. Use SDK contracts rather than importing internal Core ORM/service implementations. Package extraction and separate repos are optional after contracts stabilize; suggested logical package/repo names: agentic-company, agentic-company-sdk, agentic-studio-framework, agentic-webops, agentic-android, agentic-creative, agentic-cloudops, agentic-dataops, agentic-commerce. Record repo/registry/CI ownership before any actual creation. No 70/30 reuse result is assumed.

## 2. App identity and declarative contract

Design a small strict schema. Use actual native resource references, not an invented second resource format. Logical keys are installation-local aliases mapped by the server to stable typed native IDs. All string/collection/byte bounds, version negotiation and compatibility rules must be frozen before implementation. This example is illustrative, not an accepted current API or schema:

```yaml
apiVersion: agentic.company/apps/v1
kind: AppDefinition
metadata:
  appId: webops
  version: 0.1.0
  publisher: first-party
  title: WebOps Studio
compatibility:
  coreApi: v1
  studioSchema: v1
resources:
  teams:
    - key: web-team
      templateRef: reviewed-webops-team
  agents:
    - key: seo
      team: web-team
      revisionRef: reviewed-seo-profile
    - key: photographer
      team: web-team
      revisionRef: reviewed-product-photo-profile
  skills:
    - key: technical-seo
      revisionRef: reviewed-seo-skill
  tools:
    - key: website-read
      capabilityRef: reviewed-website-read-adapter
  workflows:
    - key: weekly-report
      revisionRef: reviewed-weekly-report
  routines:
    - key: report-schedule
      workflow: weekly-report
      initialState: disabled
requestedPermissions:
  - scope: installation
    capability: native-work-read
  - scope: selected-domain-connection
    capability: website-read
ui:
  definitionRef: webops-studio-v1
```

No actual native ID, verified revision, signature, provider capability or installed resource is asserted by this sample. Review every resolved ref and dependency. Credentials are secret references supplied through an authorized connection flow, not embedded in manifest, SDK logs, prompt, event or Git. Requested permissions are a preview, not a grant. Install never auto-enables a schedule, sends a model call, performs a real external write or signs a release. Do not allow arbitrary executable hooks, embedded JS/HTML or untrusted code from manifest. Treat domain content as untrusted data.

Proposed durable records (reuse existing equivalents where present): AppDefinitionVersion, AppInstallation, AppResourceBinding, AppOperation/receipt, AppConnectionRef, AppGrantRef and compatibility/dependency lock. Every record carries workspace/installation identity, immutable or CAS generation, source hash, actor, timestamps and lifecycle as appropriate. Unique installation request and resource logical keys are scope-bound. An App installed in two workspaces receives distinct installation IDs, bindings and authorities. Multiple instances within a workspace must have explicit distinct installation identities; do not infer scope from App name. App and Studio identifiers are not users, human reviewers or native Agents.

## 3. Installation, upgrade and rollback

1. Register a validated immutable App manifest version and reviewed source/package provenance in a local/private registry. Registration is inert.
2. Resolve a pure preview against the current Workspace and eligible resource registry. Show exact create/reuse/change/conflict actions, resource ownership, required compatibility, missing connections, requested grants and cost implications. Canonicalize preview and bind expected generation and manifest digest.
3. Authorized admin confirms exact preview and separate requested grants under the existing native authority. Recheck current policy, expected state, dependencies and app identity. Use durable request idempotency and scoped locks.
4. Apply installation transactionally where possible. Where an external or multi-service boundary cannot be atomic, persist explicit operation steps and receipts; retry only known-safe steps. Expose incomplete/blocked/unknown states and reconciliation. Never mark an install active if required bindings or authorizations are unresolved.
5. The Studio receives logical-key bindings through scoped API. It creates native work through existing preflight/quote/approval/dispatch routes (or purpose-built scoped adapters that call the same owners), and observes native state, artifacts and review. Provisioning does not itself execute work.
6. On upgrade, preview exact old/new versions and drift, distinguish app-managed fields from user-owned edits, and require explicit conflict resolution. Preserve stable IDs and user overrides. Freeze supported migrations, dependency versions and rollback policy.
7. Rollback is a new reviewed operation, not rewinding data, previous cost, external effects or revoked permissions. Uninstall first disables/revokes integration and queued new work; reconcile in-flight/unknown effects; preserve required work, evidence and user-owned resources. Deletion/retention is explicit, reference-safe and separately authorized. No destructive cascading cleanup by default.

Test duplicates, stale preview, concurrent installs, partial apply, restart, missing references, user drift, revoked admin, incompatible version, tamper, cross-installation isolation and failed compensation. No arbitrary public package execution. Require trust review, signed provenance and scoped isolation before distributing executable extensions.

## 4. API and event boundary

Publish a versioned, documented integration facade with typed OpenAPI/SDK and real contract tests. Proposed operation families: list/inspect registry versions; validate manifest; installation preview/confirm/status/upgrade/uninstall; installation bindings and readiness; scoped domain connection setup; work intake, Task/Mission creation and exact native quote/approval; run/step inspection; artifact/document read and exact review; workflow/routine operations; scoped event subscription/cursor and reconciliation. Actual URLs and DTOs follow repository conventions after source audit; do not treat these names as current endpoints.

Enforce server-side authorization on every read, action, callback and stream. Use current verified human identity and app-scoped delegated principal as applicable; service tokens are short-lived and audience-limited, never an implicit impersonation capability. Human-only review actions require the real human approval path. An app client cannot directly update core state, assign itself a privileged role, grant tools, alter reservation or acknowledge a review for another principal. Domain backend validates its own actor and installation context and uses distinct minimal credentials. Recheck current authority before dispatch, on long-lived response delivery, and before publication; already transmitted data cannot be recalled.

Events carry immutable event ID, event/schema version, installation/workspace scope, subject identity and allowed metadata, sequence/cursor and actual recorded event type. Deliver at least once with idempotent consumers; no promise of exactly-once network delivery. Reconnect handles cursor expiration through authorized snapshot/resync. Sign callback payloads, bind target and timestamp, rotate/revoke credentials, protect egress/SSRF, bound payload/queue/attempts and avoid dumping private content. Use an outbox and durable source of truth; an event is not a permission or proof of a later effect.

UI extensions use an explicit trust boundary: independent origin when appropriate, strict allowed origins/CSP, no arbitrary cross-origin token access, vetted embedding only, normal OAuth/OIDC redirect/session protections, and server-side authorization for all domain queries. Prefer safe registered components and typed configuration rather than loading arbitrary remote scripts into Core. SDK should expose actionable blocked states, stale versions, unknown/reconciliation and evidence identity rather than hiding them behind a generic success.

## 5. Studio Framework and Builder

Version the shared shell, navigation, auth/session lifecycle, accessibility, page layouts, forms, tables, chart/report widgets, artifact preview, Agent/Run/Task/Review panels, workflow actions, event client, connection readiness and installation management. Use existing design program tokens, visual references and review skills. Share components via reviewed package/module boundary, not copy/paste UI. Keep normal navigation and input focus, locale/bidi authored content, mobile and both themes, permission-denied and late-response cancellation. Never enable a control solely because the client has a capability string.

Provide a declarative StudioDefinition with identity/version, route/page composition, typed widget definitions, scoped query identifiers, resource logical aliases, approved action identifiers, and optional registered extension points. The Builder edits, validates, previews and exports that definition, creates a versioned artifact and invokes the same App install/upgrade planner. A report definition can request an authorized server-side aggregation or real artifact export. Mock data is a labeled design fixture only. Do not store arbitrary scripts or execute template expressions with full authority. Add custom domain components only for actual needs and integrate via trusted SDK boundary.

## 6. WebOps Studio — first real product

| Area | Domain responsibilities | Native Core integration |
| --- | --- | --- |
| Websites and WordPress | Website inventory, environment/connection and health metadata; WordPress/WooCommerce site/product management | Scoped domain connection, readiness, native Task/approval and tool receipts |
| SEO Center | Technical audit, crawl/search metadata, authorized Search Console/analytics sources, trends and content recommendations | Reviewed read tools, bounded research workflow, exact report/artifact sources |
| Content Studio | Editorial briefs, drafts, content variants, version/review and approved publication | Content Agent/Skills, native Tasks, immutable deliverable and effect approval |
| Photo Studio | Original product asset, editing/generation request, pose/view/style contract, variants, QC, export for site gallery | Photo/Design Agent, explicit image adapter or isolated rendering job, source/variant hashes, independent review |
| Analytics and Reports | Domain-owned KPI definitions, charts, scheduled reports and exports; data timestamp/completeness | Workflow/Routine, report Task, evidence and output review |
| Infrastructure | Site health, hosting/environment metadata and scoped change proposals | Read adapters, change plan and explicit authorized effect |
| Automation | Domain templates, schedules, rules and review gates | Native workflow version, occurrence, budget, events and attention |
| Team and settings | Display installed resources/connection status and configure domain-specific settings | App installation aliases, scoped Agent/Skill/Tool/Routine references |

First vertical slice: clean disposable Core and test site; install WebOps definition through exact preview/confirmation; provision a bounded reviewed Team/Agent/Skill/workflow set with routines disabled; connect scoped read-only test site/analytics; request a website audit; create and independently review a real versioned report; optionally prepare a product-image variant from original test assets in an explicitly supported renderer/provider test boundary; preview a publication effect; permit a real write only in authorized disposable scope with receipt; inspect cost and failure history; exercise update and uninstall. A reference image workflow must preserve original bytes and store new versions separately. No fake SEO score, invented live health, claims of production writes or arbitrary paid media generation. Real user-provider integration evidence is separate.

Later Studios: Creative (asset/brief/production/review), Android Engineering (repository/Gradle/emulator/test/artifact), CloudOps (inventory/diagnostics/approved IaC/Kubernetes actions), DataOps (catalog/quality/query/pipeline/report), Commerce (catalog/media/analytics/approved updates). Domain code is independently versioned and uses the same Core. Reuse Creative components for WebOps Photo Studio, Workbench for Android/CloudOps, workflow/report widgets across all. Develop a second vertical slice before extracting speculative generic abstractions. Each new Studio requires its own frozen domain scope, supported integration matrix, security review, real disposable fixture and acceptance; P11 does not authorize actual site/cluster/payment/store changes.

## 7. Deployment, security and evidence

Keep native self-hosted deployment supported. Start with logical modules and versioned packages in the current repository and independently build/deploy the reference Studio when the API boundary is stable. Separate repos/services only if independently releasable domain logic, isolation, credentials or measured scaling warrants it. Use isolated environments, migrations, backup/restore, health/readiness, rate/resource limits, audit/trace correlation and version compatibility. Never require a new vector store, queue, Kubernetes cluster, IdP or framework without documented need. Kubernetes can host a supported deployment profile later; do not claim a new deployment target without verification.

Preserve no-unapproved-paid-call, no-main-promotion, no-production-effect and least-privilege rules. Use actual Core work state, model reservation and effect receipts as authority. Versioned App/Studio config may be restored; authority, secrets, irreversible external state and cost are not restored by rollback. Keep package contents, signatures and licenses reviewable; public marketplace, billing/SaaS and untrusted executable distribution are conditional later decisions, not default implementation. Measure usability, reuse, latency, cost and successful task delivery only on executed matched scenarios.
