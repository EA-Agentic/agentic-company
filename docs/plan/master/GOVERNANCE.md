# Centralized policy and access management — governance direction

Recorded 2026-12-14. Owner-requested planning addition; **not implemented or accepted**. This extends the [native constitution](../assurance/A-02.md), [identity model](../KEYCLOAK_IDENTITY.md), [execution assurance](../EXECUTION_ASSURANCE.md) and [Workrooms](WORKROOMS.md). Preserve original P00 readiness, canonical requirements, native authorization and evidence. This does not authorize starting downstream source work, deploying a new service, changing an external gateway or creating a new repository.

## Ecosystem refinement

The optional Policy Control Plane is a subsystem of the broader proposed Security Fabric product. See [the ecosystem roadmap](ECOSYSTEM.md). Native GOV-01–07 and proof of independent reuse remain required; a separate concept repository does not authorize implementation or replace native authority.

## Decision: one governance architecture, two optional deployment surfaces

Agentic Company must have native policy enforcement regardless of external infrastructure. Build the first integration around the existing native authority and versioned configuration. Design the policy administration/decision interfaces as reusable contracts; evaluate existing engines and control planes before writing a new engine. A separately deployable, self-hosted **Policy Control Plane** (working name) is a conditional companion product, not a mandatory dependency. It may govern other tools/gateways through explicit adapters. Prove reuse with at least two independently governed consumers before extracting a standalone product. Prefer reuse of OPA Control Plane or an existing equivalent where it satisfies the requirements; build only demonstrated missing capabilities.

| Boundary | Ownership |
| --- | --- |
| Identity provider (IdP) | Keycloak/OIDC or validated identity provider; authentication, stable subjects, claims, service identity |
| Access management | Scoped resource/action catalog, role/group mappings, access requests and approvals, time-bound grants, delegation, access review and revocation; native resources retain their existing authoritative grant records |
| Policy Administration Point (PAP) | Drafts, versioning, policy-as-code, validation, review, simulation, bundle distribution, fleet status and audit view |
| Policy Decision Point (PDP) | Evaluate verified subject/action/resource/context and exact policy/data version; return structured allow/deny and diagnostics |
| Policy Information Point (PIP) | Trusted identity, resource, relationship and runtime attributes; no untrusted claim injection |
| Policy Enforcement Point (PEP) | Core, gateway, worker or adapter checks at actual action boundary; external decisions never execute a side effect themselves |
| Native Core | Owns business state, current membership/grants, context, budget reservations, exact approvals, protected effects and evidence; never delegates these invariants to an external allow |

The control plane manages policies centrally; use local/near-service evaluation where appropriate to reduce latency and availability coupling. A distributed PDP is not a second authority over native records. The Core works without an optional external service in its explicitly configured native profile; a profile that *requires* an external policy must deny/block if the required decision cannot be obtained. Never switch profiles automatically on failure.

## Policy and access model

- Reuse A-02 typed hierarchy. Platform invariants and current denies remain non-overridable. Workspace/department/project/mission, Agent, connector and optional Workroom constraints only narrow effective scope, allowed operations, budgets and duration or add mandatory review. Workroom is not a security tenant. Native actor and delegation identity remain distinct from service identity.
- Add a reviewed resource/action vocabulary for human and non-human principals: Agent, service, workflow, application, model, MCP server/tool/resource, data source, artifact, secret reference and protected external effect. Authenticated principal, delegation chain, workspace, target, action, exact revision and request context must be resolved from trusted sources, not accepted from arbitrary prompts or client headers.
- Candidate controls: RBAC, ABAC, relationship-based checks where needed, access requests, least privilege, time-bound/JIT grants, separation of duties, periodic access review, session/grant revocation, per-Agent/tool/model/data restrictions, budget/usage ceilings, environment/network/egress constraints and effect-specific review. Use existing grant and budget owners; do not build a parallel ledger or identity provider. Policy does not store raw secrets or grant itself credentials; credential issuance/rotation belongs to separately approved identity/secret systems.
- Decision contract: typed principal/action/resource/context, trusted attributes, exact policy revision/data freshness, correlation and request identity; response contains allow/deny, stable reason/decision ID, version, expiry and typed obligations if supported. Validate contract, audience and transport; bind decision to exact action and resource. Unknown obligations, missing required data, error or stale decisions must fail closed for protected actions.
- Final native authorization requires live native permission AND any explicitly required policy decision AND all budget, approval, scope, revocation and execution fences. An external allow cannot widen access. Recheck at actual dispatch and after waiting/checkpoint; do not assume a prior authorization survives state change. Budget reservation and side-effect idempotency remain transactional native checks.
- Support shadow/simulation as a non-enforcing observation only, reviewed promotion, bounded rollback and emergency deny/revocation. Distinguish active bundle, distribution status and policy evaluation version. Bound cached bundle/data/decision lifetime and explicitly test revocation/freshness during outages; no indefinite cached allow or silent fallback. Rollback never undoes live revocations, costs, approvals or effects.
- Audit policy authoring, review, activation and decision/PEP outcome separately; correlate with native Run/Task/receipt. Redact secrets, tokens and sensitive inputs, bound retention and access. No model or Agent can activate its own grants or policy.

## Integration research and sequencing

| Target | Intended role | Initial boundary |
| --- | --- | --- |
| [OPA / Rego](https://www.openpolicyagent.org/docs/integration) and [OPA Control Plane](https://www.openpolicyagent.org/docs/ocp) | General policy engine and centralized Git/bundle management | First candidate for policy-as-code and distribution; test exact supported versions |
| [Cerbos](https://docs.cerbos.dev/cerbos-hub/) | Resource-centric authorization PDP and optional management control plane | Compare standalone PDP and control-plane capabilities; do not assume managed Hub is self-hosted |
| [Cedar](https://docs.cedarpolicy.com/) | Typed authorization policy language/engine | Compare resource/role/attribute model, schema and error handling |
| [OpenFGA](https://openfga.dev/) | Relationship-based authorization | Conditional relationship adapter, not general policy/budget engine |
| [Keycloak](https://www.keycloak.org/docs/latest/authorization_services/) | Identity federation and optional authorization services | Existing native OIDC integration first; evaluate authorization capabilities without replacing native grants |
| [AuthZEN](https://openid.net/wg/authzen/specifications/) | Vendor-neutral PDP/PEP authorization API | Candidate interchange interface; map semantic differences explicitly, no compliance claim |
| [Envoy ext_authz](https://www.envoyproxy.io/docs/envoy/latest/configuration/listeners/network_filters/ext_authz_filter.html) | Gateway enforcement adapter | Disposable HTTP/gRPC authorization lab; backend native authorization still required |
| ContextForge / MCP gateways | Tool discovery, access and invocation enforcement | Verify actual supported hook/API in selected version; distinguish list filtering from invocation; first read-only disposable example |
| LiteLLM / model gateways | Model and key scoping, budget-policy intersection | Verify supported proxy extension points; no double billing or bypass of native spend reservation |
| Kubernetes / service mesh / CI | Workload/admission or gateway policy | Later explicit profiles; no assumed integration or production deployment |

Do not build all engines at once or claim automatic conversion between Rego, Cedar, Cerbos or relationship models. Evaluate an OPA adapter and a standards-shaped request contract first; compare existing management capabilities and document gaps. Add a second adapter only after a concrete need. Integration targets are research/planned, not supported product features.

## Governance workstream — dependency-aware planning

This is a cross-cutting supplemental **GOV** track; not a new counted master phase or a duplicate of the original 171 cards. Map overlap to A-02, identity/permission, GitOps, protocol and production-readiness cards. Existing M0–M9 gaps stay in P00. After P00 readiness, only activate bounded dependency-ready packets; reconcile scope with MASTER-P05/P06/P09/P10/P11 before relevant execution, routing or module/Workroom publication. Freeze exact paths, schema, locks, versions and gates before coding.

| Package | Deliverable | Exit evidence |
| --- | --- | --- |
| GOV-01 | Baseline audit, ownership/threat model, PEP inventory, policy engine/control-plane comparison | Exact native and external boundaries; existing controls mapped; no duplicate authority |
| GOV-02 | Typed policy/access and decision contract, native adapter interface | Scope, deny precedence, delegation, mandatory obligations, error/freshness and unknown action checks |
| GOV-03 | Versioned policy administration, GitOps, approvals, simulation, access request/JIT/review lifecycle | Exact preview/activation, separated author/reviewer, no self-grant, conflict and revocation tests |
| GOV-04 | First external PDP integration and distributed bundle/status lifecycle | Isolated OPA/reference tests, signed/reviewed version policy, fail-closed required profile, outage/revocation/rollback checks |
| GOV-05 | Gateway and model/tool enforcement adapters | Disposable second consumer (e.g. ContextForge or Envoy); actual invocation check, verified identity binding, no list-only or header bypass; LiteLLM separately qualified |
| GOV-06 | Unified administration UI and audit/observability | Current access and effective-policy explanation, decision/receipt correlation, redaction and role isolation |
| GOV-07 | Standalone companion evaluation and interoperability | Two verified consumers, independent deployment/API contract, recovery/HA/upgrade evidence, license/security decision; extract only if justified |

Reference demo: native Agent requests an allowed read tool, a denied write tool, and a human-reviewed scoped effect in a synthetic lab. Check revoked grant during queued execution, delegated scope escalation, stale policy version, PDP outage, forged identity/decision, gateway bypass, cross-workspace leakage, budget race and audit redaction. Demonstrate the same policy management workflow with an independent gateway without sharing native credentials or bypassing backend authorization. Record actual decision IDs, revisions, source and fixture evidence; no simulated result counts as passed.

## Handoff and product separation

Start with native governance enforcement + reusable integration contracts, not a new product or microservice. If the second consumer proves the need, extract a separately versioned Policy Control Plane with native Agentic Company integration, independent SDK/API, and deployment/recovery. The companion must be independently useful with non-Agentic Company services, without duplicating Keycloak, policy engines or business work state. New repository/service, public packaging and licensing require explicit recorded scope and review. Codex owns test, security, integration/build and isolated deployment evidence under the existing master assignment; no external effects, production changes or main application promotion are authorized.
