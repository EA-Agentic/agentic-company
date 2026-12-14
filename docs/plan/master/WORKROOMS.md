# Workrooms and capability composition — product direction

Recorded 2026-12-14. This is the owner-requested public product direction and an architectural refinement for MASTER-P09–P11. **Planned, not implemented.** The previous App/Studio architecture and original master catalog are retained as the historical implementation baseline. Before any P09–P11 source packet is activated, reconcile its contracts, exact dependencies, schemas and acceptance with this direction. Preserve card IDs, evidence, P00 readiness and all security/release boundaries. Do not create a second runtime or silently rename existing APIs, tables or resources. No runtime work, main application promotion or production release is authorized by this document.

## Product vocabulary and ownership

| Concept | Responsibility |
| --- | --- |
| Company / Workspace | Existing native organization and resource/authorization boundary; no new company table implied |
| Workroom | Customizable work experience within a Workspace: navigation, pages, dashboards, forms, selected resource references and views. Not a new tenant, execution runtime, identity or permission grant |
| WorkEnvironment | Candidate internal type name, not a frozen API or database schema |
| Workroom Builder | Visual and AI-assisted authoring of draft definitions; versioned preview, validation, explicit authorized publication |
| Workroom Template | Reusable starting definition; clone/fork or reference with explicit upgrade policy |
| Module | Versioned domain package, owns its domain contracts and optional domain storage/adapters, exposes reusable capabilities and components |
| Capability | Stable typed operation or bounded reusable work contract with owner, version, input/output/effect schema, scope, limits and evidence |
| Connector | Scoped external endpoint/transport with separate credentials and allowed operations |
| Component | Approved declarative UI element bound to authorized data or actions; no arbitrary executable UI configuration |
| Solution | A curated combination of modules, Workroom templates and workflows for an outcome; not a separate execution engine |
| Registry / SDK | Discover, resolve, validate and distribute versioned definitions and extensions under explicit trust/compatibility policy |

## Layered model

1. **Native Core** retains Agents, identity, work, Mission/Task/Run lifecycle, authorization, memory, knowledge, model budgets, exact reviews, receipts and audit.
2. **Application Platform and SDK** provide scoped extension, installation, lifecycle and integration contracts. An optional backend is owned by a domain module only when its data, integration or isolation needs justify it.
3. **Capability ecosystem** provides shared operations, domain modules, connector bindings, workflows and reusable UI components. A single authoritative implementation should serve multiple Workrooms where semantics actually match.
4. **Composition Engine and Builder** resolve pinned definitions and dependencies; produce inert preview/diffs and use approved component schemas. Workroom definitions reference existing native resources; the server validates every binding. AI-generated definitions are drafts, not trusted code or permissions.
5. **Workrooms** present role- or outcome-specific experiences in one Workspace. Users can combine modules across domains, reuse native Agent identities and move between Workrooms without duplicating work records.

Do not force all domain logic into Core. Do not invent a universal generic operation for genuinely different domain semantics. Prefer a modular monolith and proven typed boundaries first; extract a package or service only with measured reuse, independent ownership or isolation need.

## Governance boundary

The [governance workstream](GOVERNANCE.md) is a cross-cutting authority refinement. Workrooms never become independent policy tenants or grant issuers. All bindings and actions retain live native enforcement; any required external decision can only further restrict the action.

## Lifecycle and cross-Workroom composition

- Define a draft using a template, visual builder or AI proposal. Resolve exact module, capability and component versions; preview dependency changes and resource bindings.
- Separate module installation from Workroom publication. Neither grants credentials, enables schedules, calls a paid model or executes external effects. Show requested grants separately and enforce live authority at dispatch.
- Workroom definitions have revision history and reviewed publication. Updates must preserve user-owned edits and stable references or surface conflicts. Resolve invalid/missing versions as blocked, not silent fallback.
- A Mission may select authorized capabilities surfaced in different Workrooms, but binds to native Tasks/Runs and exact artifact/receipt references, not UI navigation. Cross-Workroom discovery does not grant access. Cross-workspace reads, writes or delegation remain denied unless explicitly supported and authorized by existing native contracts.
- Unpublishing a Workroom removes its presentation, not shared agents, domain records, receipts or modules. Uninstall a module only after dependency/retention/revocation checks; keep user-owned and audit data according to policy.
- Maintain access checks at data binding, discovery, preview, publication and actual execution. Never interpret a Skill, model output, manifest or component as authority. Use the existing native budget, unknown-effect reconciliation, audit and review paths.
- Catalogs/marketplace initially support private reviewed distribution; public executable distribution, arbitrary scripts, SaaS billing and unreviewed external effects remain deferred.

## Mapping to master phases

| Existing phase ID | Refined product direction | Required evidence before acceptance |
| --- | --- | --- |
| MASTER-P09 | Modular Application Platform, Capability Registry & SDK | Typed versioned module/capability contract; inert registration; exact install preview; scoped data/actions; upgrade/revoke tests |
| MASTER-P10 | Workroom Builder & Composition Engine | Visual and AI-draft paths, safe component registry, versioned composition, bindings, preview/publish, compatibility, denied access and accessibility |
| MASTER-P11 | Reusable Modules, Workroom Templates & Solutions | First WebOps reference and second overlapping Creative reference; measured reuse of at least media/reporting where appropriate; third composite Digital Agency example without duplicate runtime or grants; private catalog lifecycle and negative tests |

Existing 7/6/7 package groups remain the coordination denominator until exact child-card mapping is reviewed. Reconcile MP09-01–07, MP10-01–06 and MP11-01–07 before implementation; do not treat these bullets as accepted source cards. Existing M0–M9, Memory and Design plans and gates remain unchanged.

## Reference proof

A disposable workspace has WebOps and Creative Workrooms, both bound to the same reviewed media/reporting capability versions. Build a third Digital Agency Workroom from both without duplicating agent identities, module implementation, budgets or artifact records. A synthetic online-store Mission exercises dependencies, exact output handoff, review, permission denial/revocation, missing-version blocking and removal of one Workroom without breaking the other. Any real external mutation, paid call, provider integration or production claim remains separately authorized and evidenced. Expand CloudOps, DataOps, Android Engineering and Commerce only after the reusable boundaries are demonstrated.

## Naming and evidence

Use **Workrooms**, **Workroom Builder**, **Workroom Templates**, **Composition Engine**, **Modules**, **Capabilities** and **Agentic SDK** in public messaging. Studio may remain a template label (e.g. Creative Studio); historical Agent Studio UI or existing routes are not renamed by this decision. Naming is a product direction, not a trademark clearance or tested user preference. See [master roadmap](ROADMAP.md), [prior architecture](ARCHITECTURE.md) and [brand program](../../branding/README.md).
