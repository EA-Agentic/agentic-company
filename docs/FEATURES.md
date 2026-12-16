# Capability inventory

This inventory separates the published alpha, active development candidate and target product. Source checkpoint: [eac338a](https://github.com/ehsanasadi72/agentic-company/commit/eac338aecd831322da29cca4bcfe77c968e29977) (2026-12-02). A current capability does not mean all installation profiles or production gates have passed.

| Area | Alpha / development behavior | Target and remaining acceptance |
| --- | --- | --- |
| Workspace and work | Workspaces, Projects, Goals, owners, Tasks, prerequisites, Missions, List/Board and review queues. Development recovery improves Home, Work and Mission composition. The same bounded Work summary is surfaced across Home, Work and Team, with actor-private run counts restricted to the selected Project when project-filtered. The workspace command menu suppresses create actions for archived workspaces; private Assistant drafts survive same-identity session/permission refreshes; readiness blockers link only to known in-workspace destinations. | Codex API/scope/PostgreSQL checks, same-fixture visual review and the Workspace UX acceptance gate (M0/M1). |
| Assistant and Agent profiles | Private intake, configured replies, consultations, assigned model and Skills. Project background is not a grant or guaranteed execution scope. | Contract-bound delegation, stable context, controlled task waves and explicit continuation (M2). |
| Native execution | Existing planning, advisory, code proposal/application and QA families; separate worker and admission paths. Development adds scoped native run inspection and read-only action readiness with server-authored next-step guidance. | Converge remaining family controls and admission gaps, durable interruption/recovery and verification (M2/M8). |
| Deliverables and review | Managed artifacts, work reports, research Markdown export, exact task versions and effect-specific review. DEL-01 adds a scoped read collection for existing outputs with exact byte/receipt identities and native Run research references. | Generic immutable delivery revisions and exact evidence-bound decisions (M2). |
| Knowledge and Skills | Versioned sources and Skills, scoped reads and provenance, citation-checked export. CTX-01 adds pinned-context metadata to previews, exact per-call payload and receipt hashes at the committed send fence, and authorized private Run context inspection. Planning and consultation sends record provenance; the Task consultation context reader rechecks current work, Project and source authority before returning exact call metadata. | Broader versioned memory, retrieval and forgetting evaluation, safe registry workflows (M3/M7). |
| Identity and Team | Native workspace roles, experimental OIDC, browser session inventory/revocation, audit history and export; ORG-04/ORG-05 add subject-bound one-time invitations and their administration/acceptance UI (acceptance pending). | Team journeys, Keycloak-compatible directory/group mappings and real IdP/scope acceptance (M3/M8). |
| Tool and model configuration | Typed built-in tool contracts and grants; model profiles, capacity, pricing, budget records and scoped approved MCP discovery. TOOL-01/RUN-02/RUN-03 connect the bounded private-read bundle resolver to exact admission quotes, persisted Run policy, sequential dispatch and the conversation grant selector. Acceptance evidence remains pending; write and delegated authority are not enabled. | Native registries, credential lifecycle, version pinning, safe invocation and reviewed protocol gateway (M6). |
| Automation | Existing Missions and task dependencies; no claim of general reviewed routine or trigger engine. | Bounded routines, triggers, scheduled work, isolated Workbench and effect reconciliation (M4). |
| Workspace GitOps | Repository source control and selected Git worker flows. Development adds immutable Agent profile snapshots (0119), typed Agent/Skill history and exact field comparisons, with contextual UI. Existing Skill revisions remain authoritative. | Exact Run pins, native configuration repository, branches, reviewed diffs, transitive dependency locks and atomic activation/rollback remain open (M5). |
| Protocol ecosystem | Approved MCP discovery and operator-classified, argument-free native read exist in the active development source; grant-scoped native inbound service and virtual gateway JSON paths have scoped synthetic SDK evidence. | General arguments, remote writes, external IdP and full protocol compatibility remain unqualified; broader A2A/ACP adapters and interaction standards are staged (M6). |
| AgentOps and evaluation | Cost/run records, diagnostic counts, audit and fixture/browser tests; verification boundaries are recorded. | Correlated telemetry, evaluation Arena, controlled improvement, restore, quotas and security/operational gates (M7/M8). |
| Deployment and release | Self-hosted Docker Compose Local candidate and experimental network installation; CI and documentation bundles. | Exact release candidate, tested upgrade, rollback and supported adoption (M8/M9). |

## Native product invariant

The platform owns Agent identity, authorization, durable work state and review decisions. Model endpoints and optional adapters do not take over these responsibilities. Registry-backed chat and advisory admission do not prove workspace spend enforcement for every retained direct planner or patch path. The [action-path inventory](plan/ACTION_PATHS.md) records those exceptions.

See [M0/M1 implementation status](plan/IMPLEMENTATION_STATUS.md), [Architecture](ARCHITECTURE.md), [Public readiness](PUBLIC_READINESS.md), [Program roadmap](plan/PROGRAM_ROADMAP.md), [Execution assurance](plan/EXECUTION_ASSURANCE.md), [Integration](plan/INTEGRATION.md) and [Validation](plan/VALIDATION.md).

Progress comes from accepted card records, not this inventory. A feature may exist without its entire acceptance milestone being complete.

### Native configuration repository (M5 development)

[PR #61](https://github.com/ehsanasadi72/agentic-company/pull/61) adds Agent/Skill configuration commits, exact dependency references, branch histories and reviewed merge under Settings. These are native configuration records, not external Git or live configuration activation. Full resource coverage, run pins, release channels and rollback are still open.

### Native routine template preparation (M4 development)

[PR #62](https://github.com/ehsanasadi72/agentic-company/pull/62) adds reviewed workspace-only text templates with credential-free model/version pins, finite allowance and deterministic schedule preview. Review does not activate or schedule anything; no occurrence history, webhook, or automatic execution is claimed.

## Current source qualification checkpoint — 2026-12-16

The inventory above retains its historical source checkpoint. At [b20741919581](https://github.com/EA-Agentic/company/commit/b207419195811dc0871a9f05f49e8ba86ac37a39) the [MCP catalog](MCP_CATALOG.md), [scoped native read](MCP_READ_OPERATION.md), [SDK fixture](acceptance/assets/mcp-sdk/README.md), [operations trace and diagnostics](OPERATIONS.md) and [public readiness](PUBLIC_READINESS.md) distinguish implemented bounded behavior from unqualified general behavior. The [P0 readiness checkpoint](plan/PRODUCT_READINESS_P0.md) supplies a dated count from both canonical ledgers, not a feature-completion claim.
