# Public architecture atlas

[Current diagram files and checksums](assets/circuit/index.json) · The blue and turquoise illustrations preserve the original labels and architecture. Earlier review records apply to the original files.

Versioned source atlas for BRAND-04. All diagrams are original source diagrams, not screenshots, platform measurements or deployed topologies. Existing Company visuals and historical captures are retained. Current capabilities and gate evidence remain authoritative in the source inventory and separate acceptance records. Diagrams that combine current concepts and targets make that distinction in their captions.

## Ecosystem topology

![Current alpha versus concept portfolio](assets/circuit/portfolio-status.svg)

**Maturity map:** Company alone has active alpha source. Gateway, Security Fabric, Context Engine and Model Engine are concepts; dashed edges are optional future contracts. Platform is coordination, not a sixth runtime. Company Bootstrap is historical.

![Target ecosystem with optional contracts](assets/circuit/platform-architecture.svg)

Five independently useful product targets; Company is the only existing alpha application. Platform coordinates compatibility and documentation. See [ecosystem architecture](../ARCHITECTURE.md), [ownership](../PRODUCT_BOUNDARIES.md) and [separation roadmap](../SEPARATION_ROADMAP.md).

## Native Core and lifecycle

![Current Company Local alpha topology](assets/circuit/alpha-runtime.svg)

**Current source:** a single trusted operator can explore a synthetic workspace via Local Compose; React/Web and same-origin FastAPI use PostgreSQL, with separate model, Git, execution and QA roles. Optional model calls need approved configuration; the experimental network/OIDC profile is separate. This is a logical source view, not a deployed topology or production qualification. See [public readiness](../../../PUBLIC_READINESS.md) and [deployment](../../../DEPLOYMENT.md).

![Native-first core target](assets/circuit/program-architecture.svg)

The application owns work and live scope. The core target separates intent, approved contract, bounded execution, evidence and independent review. See [current architecture](../../../ARCHITECTURE.md), [execution assurance](../../EXECUTION_ASSURANCE.md) and [capability inventory](../../../FEATURES.md).

![Organizations and work](assets/circuit/organization-work.svg)

Workspace, project, Agent and Task are native concepts; the combined lifecycle is a direction and has individually gated contracts.

![Admission, bounded attempt, unknown outcome and review](assets/circuit/effect-evidence.svg)

**Target evidence flow:** admitted work may have a known or unknown result; reconcile ambiguity before continuing, do not replay automatically. Independent review checks exact criteria/artifacts; delivery acceptance is not inferred from a model response, Task status, send fence or approval. Individual native capabilities have their own acceptance gates.

## Workrooms and reusable capabilities

![Workroom target](assets/circuit/oss-workroom-architecture.svg)

Workrooms are configurable views and module composition, not separate execution identities or security boundaries. The Builder and cross-Workroom composition are targets. See [Workrooms](../../master/WORKROOMS.md).

![Target reuse](assets/circuit/oss-capability-reuse.svg)

![Target cross-Workroom mission](assets/circuit/oss-cross-workroom-mission.svg)

## Native harness and orchestration

![Native harness target](assets/circuit/native-harness.svg)

Separate admission, execution, external effect and review. An unknown effect requires reconciliation, not automatic replay. See [execution assurance](../../EXECUTION_ASSURANCE.md) and [master architecture](../../master/ARCHITECTURE.md).

## Context and memory

![Governed memory target](assets/circuit/memory-lifecycle.svg)

![Standalone Context Engine target](assets/circuit/context-engine-architecture.svg)

**Boundary:** native memory remains with Company until a separate qualified consumer and migration gate exist; the concept owns scoped derived data only, and the origin owns live grants. Reauthorize at retrieval and consumption, including erasure, revocation and provenance.

See [Native Memory](../../memory/README.md) and [Context Engine concept](../readmes/context-engine/README.md). Origin grants, deletion and scoped context are prerequisites, not optional decorations.

## Protocols, identity and security

![Narrow current native MCP read](assets/circuit/mcp-scope.svg)

**Current alpha subset:** explicitly approved endpoint and tool, saved catalog digest and reviewed native grant; dispatch rechecks live scope and sends only empty arguments. Bounded JSON text result and native receipt; changed catalog, invalid result or uncertain timeout stops continuation. Separate inbound native JSON routes are grant-scoped; no general protocol, SSE, arbitrary arguments, mutation, credential forwarding or full OAuth/OIDC claim. See [MCP operation](../../../MCP_READ_OPERATION.md), [MCP catalog](../../../MCP_CATALOG.md) and [pinned SDK evidence](../../../acceptance/assets/mcp-sdk/README.md).

![Target policy composition decision](assets/circuit/authority-gate.svg)

**Target authorization:** current native constraints always prevail. An external PDP decision is necessary only in an explicitly required profile; valid allow and known obligations must also hold. A native deny is never overridden, and a required missing/stale/unknown decision blocks protected work. Model replies, routes and memory never grant authorization.

![AI Gateway target](assets/circuit/gateway-architecture.svg)

![Centralized governance target](assets/circuit/oss-policy-control-plane.svg)

![Security Fabric target](assets/circuit/security-fabric-architecture.svg)

MCP, A2A and ACP are staged protocol directions; no complete conformance claimed. External policy decisions can only narrow native authority. See [interoperability](../../INTEROPERABILITY.md), [governance](../../master/GOVERNANCE.md) and [integration contracts](../INTEGRATION_CONTRACTS.md).

![Optional cross-product contracts and separate data ownership](assets/circuit/ownership-contracts.svg)

**Target contract map:** Company owns native work and grants; Gateway owns transport records; Security Fabric owns policy decisions and security findings; Context Engine owns explicitly authorized derived context; Model Engine owns model lifecycle records. Each has independently useful approved consumers and its own persistence. Dashed connectors are optional versioned contract family members, not a required call sequence, and shared writable databases are excluded. See [product boundaries](../PRODUCT_BOUNDARIES.md) and [integration contracts](../INTEGRATION_CONTRACTS.md).

## AgentOps and Model Engine

![Model-lifecycle target](assets/circuit/model-engine-architecture.svg)

![AgentOps records and evaluation target](assets/circuit/agentops-model.svg)

Current run/cost records and configurable profiles are documented; advanced routing, evaluation and Arena are staged. See [models](../../../MODEL_CONNECTIONS.md) and [master roadmap](../../master/ROADMAP.md).

## Deployment and roadmap

![Deployment profile boundaries](assets/circuit/deployment.svg)

The Local installation is an alpha candidate, network profiles are experimental; independent product distribution is a concept. See [deployment instructions](../../../DEPLOYMENT.md), [readiness](../../../PUBLIC_READINESS.md) and [releasing](../../../RELEASING.md).

![Original M0–M9 roadmap](assets/circuit/program-roadmap.svg)

The original 171-card program and master P00–P11 remain separately tracked. The atlas supplies no progress percentages, runtime acceptance or release permission.

![Existing ECO separation roadmap gates](assets/circuit/separation-gates.svg)

**Target separation roadmap:** ECO-00 publication and review; ECO-01 exact Company/P00 readiness; ECO-02 Gateway and Security Fabric contracts; ECO-03 Context Engine; ECO-04 Model Engine; ECO-05 optional distribution. Stage IDs and gates are unchanged. Each product requires independent useful consumption and its existing negative/upgrade/rollback and evidence gates; sequence is not a completion claim. See [separation roadmap](../SEPARATION_ROADMAP.md).

## Verification boundary

ChatGPT authors source and records paths, provenance and current-versus-target labels. Codex owns XML, accessibility, exact-candidate rendering and build review; owner approves identity. Existing source diagrams remain in Git history. New assets have no third-party image dependency. No new UI capture, demo video, deployment or provider action is included.

## BRAND-04 atlas completion receipt — 2026-12-16

Source review at [632fd0412d1e](https://github.com/EA-Agentic/company/commit/632fd0412d1ea40c28a4f09a10d03369f7adebc8). BRAND-02 [PR #223](https://github.com/EA-Agentic/company/pull/223) was merged after normal CI and Documentation. This packet expands the existing atlas, not the execution roadmap. The 15 previously linked diagrams are retained, the previously separate Context Engine diagram is now linked, and **seven new focused SVGs** provide current-source, target, maturity and qualification views. Total atlas illustrations: **23**. Existing duplicate ecosystem source was also inspected. The single old Core diagram change is a text-size correction to fit “Execution dependencies” inside its card; original content, layout semantics and Git history are retained. Historical screenshots, hero assets, acceptance data, companion repository settings and product implementation are unchanged.

### Reading and traceability map

| View | Maturity / interpretation | Source of truth |
| --- | --- | --- |
| Current versus target portfolio and ecosystem | Only Company alpha; all dashed collaborations target | [Ecosystem architecture](../ARCHITECTURE.md), [product boundaries](../PRODUCT_BOUNDARIES.md), [product status](../PRODUCT_STATUS.md) |
| Company Local alpha view | Active source logical view; no production installation claim | [Architecture](../../../ARCHITECTURE.md), [readiness](../../../PUBLIC_READINESS.md), [deployment](../../../DEPLOYMENT.md) |
| Organization, work, Core and lifecycle | Current native concepts; target unified lifecycle and individual gates | [Execution assurance](../../EXECUTION_ASSURANCE.md), [capabilities](../../../FEATURES.md), [master architecture](../../master/ARCHITECTURE.md) |
| Workrooms, reusable capability and mission composition | Target; no second executor or implicit permissions | [Workrooms](../../master/WORKROOMS.md), [master roadmap](../../master/ROADMAP.md) |
| Harness, external effects and evidence | Mixed source primitives and target sequence; independent exact review | [Execution assurance](../../EXECUTION_ASSURANCE.md), [release candidate record](../../../acceptance/release-candidate.md) |
| Native Memory / standalone Context Engine | Native plan and future concept, no extracted service | [Memory program](../../memory/README.md), [product boundaries](../PRODUCT_BOUNDARIES.md) |
| MCP and Gateway | Explicit current bounded subset; full Gateway/other protocols target | [MCP operation](../../../MCP_READ_OPERATION.md), [catalog](../../../MCP_CATALOG.md), [interoperability](../../INTEROPERABILITY.md) |
| Identity, native authorization and Security Fabric | Current native grants; optional external policy target | [Public readiness](../../../PUBLIC_READINESS.md), [governance](../../master/GOVERNANCE.md), [integration contracts](../INTEGRATION_CONTRACTS.md) |
| Independent product contracts | Target, owned persistence, versioned interfaces and optional adapters | [Product boundaries](../PRODUCT_BOUNDARIES.md), [integration contracts](../INTEGRATION_CONTRACTS.md) |
| AgentOps, model calls and Model Engine | Current diagnostics and reservations; future model lifecycle | [Model connections](../../../MODEL_CONNECTIONS.md), [operations](../../../OPERATIONS.md), [product boundaries](../PRODUCT_BOUNDARIES.md) |
| Deployment, separation and roadmap | Alpha Local, experimental server, target separation; original ECO/M/P identifiers | [Deployment](../../../DEPLOYMENT.md), [separation roadmap](../SEPARATION_ROADMAP.md), [program roadmap](../../PROGRAM_ROADMAP.md), [master roadmap](../../master/ROADMAP.md) |

### Source and rendering evidence

The original [machine-readable atlas manifest](assets/atlas-manifest.json) records exact baseline and new/corrected Git blob identity, paths, SHA-256 for changed SVGs, maturity and source-review scope. All 17 prior SVG paths (15 linked + Context Engine and duplicate ecosystem asset) and eight changed/new SVG files parsed as XML, carried titles/descriptions and rendered locally using Inkscape 1.4. Contact-sheet review inspected the existing and new diagrams, corrected the overflowing Core label, separated optional contract branches from each other, and improved lower caption spacing. Final changed SVGs were rendered again. This is local source QA; it is **not** exact browser/MkDocs/GitHub theme/mobile accessibility acceptance, independent Codex review, deployment or runtime conformance.

The seven original diagrams used dark backgrounds. The current diagrams use a white background, readable title hierarchy, explicit status labels and textual descriptions. Each has adjacent explanatory text and source links so the relationship is readable even when the image is reduced on mobile. Do not rely on color alone; dashed links are described as optional/conditional. Open the full SVG for detailed diagrams. Existing larger legacy Core/Workroom/roadmap diagrams can require full-width zoom; do not certify mobile readability before independent checks.

### Completion gate

| Desk task | Result |
| --- | --- |
| Inventory and reconcile existing 15 atlas illustrations plus two related sources | Complete |
| Verify current-versus-target maturity and source ownership / contract map | Complete |
| Add seven missing focused diagrams and standalone Context Engine reference | Complete |
| Preserve existing diagram semantics; correct one legacy text fit | Complete |
| Record source evidence, descriptions, manifest and local render checks | Complete |
| Add traceability index and independent review packet | Complete |
| Codex exact-candidate XML, links, strict docs build, browser accessibility/light-dark/mobile check | Pending |
| Owner visual/representative approval and publication integration (BRAND-08) | Pending |

Six desk deliverables complete (not a new roadmap denominator or overall acceptance). No new runtime tests, feature claims, benchmarks, releases, deployments, licensing changes, public settings changes or funding application performed. Historical acceptance and architectural decisions remain authoritative.

## Integration and feature companion

BRAND-04 atlas merged through [PR #225](https://github.com/EA-Agentic/company/pull/225) after successful CI and Documentation. Source merge: `9cd71468b1822031494631d174c04746167aa650`. Independent browser/mobile/theme and accessibility review remains separate. See [BRAND-05 feature illustrations](FEATURE_ILLUSTRATIONS.md) for role-specific bounded current alpha examples and clearly labeled proposed Workroom/governance examples; they supplement rather than replace the 23-diagram atlas.
