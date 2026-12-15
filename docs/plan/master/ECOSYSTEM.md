# EA Agentic Platform — ecosystem and separation roadmap

> **Canonical repository:** [EA-Agentic/company](https://github.com/EA-Agentic/company). The earlier organization bootstrap is historical.

> **2026-12-14 refinement:** [Canonical ecosystem program](../ecosystem/README.md) now records verified Organization names, product ownership, migration, contracts and publication policy. Model Engine replaces the working name ModelOps; the actual repositories are gateway and company. Company remains in the original repository; its new namespace is documentation only. The previous bootstrap table below is historical proposal, superseded by the verified [organization inventory](../ecosystem/GITHUB_ORGANIZATION.md). No transfer is authorized.

Owner direction, 2026-12-14. Planning only: no new product implementation, release, migration or integration is claimed. The working umbrella name is **EA Agentic Platform**; **EA Agentic** is the short brand and proposed GitHub namespace `ea-agentic`. "Ecosystem" describes the collection of products and integrations. Name availability, trademark clearance and organization creation are not established here.

**Open Infrastructure for the Agentic Era.**

This direction complements the [master program](README.md), [Workrooms](WORKROOMS.md), [Governance](GOVERNANCE.md) and [Native Memory](../memory/README.md). Preserve original P00 readiness, canonical cards, evidence, and native authority. Do not activate downstream implementation solely because a new repository or README exists.

## Independent products, unified platform

| Product | Primary responsibility | Initial state |
| --- | --- | --- |
| Agentic Company | Native Agent identity, Harness, orchestration, Workrooms, missions, tasks, workflows, team management, delivery review and AgentOps | Existing alpha; continue the canonical program |
| Security Fabric | AI/agent security, policy and access management, runtime enforcement adapters, model/data/supply-chain assurance, detection and security evidence | Independent concept; native GOV work remains |
| AI Gateway | Model, tool and agent connectivity, MCP/A2A mediation, provider routes, transport controls and receipts | Independent concept; integrate existing gateways first |
| Context Engine | Memory, knowledge, retrieval, provenance, context assembly/compaction, retention and deletion | Future product; develop native Memory first |
| ModelOps | Local/self-hosted datasets, training, fine-tuning, evaluation, optimization, artifact registry, model serving and lifecycle | Future product; use existing model engines |

CloudOps, AgentOps, DataOps, SecOps and other operational experiences remain Agents, modules, Workrooms and integrations in Company. They are not separate products by default. Do not rebuild Kubernetes, inference engines, policy engines, IdPs or telemetry collectors.

## Ownership and integration

Company owns native business work, Agent identities, approval, budget reservations and verified delivery. Security Fabric can manage external policy and security findings; every PEP retains native checks and an external allow cannot override a native deny. Gateway owns requests, routing, protocol mediation and transport evidence it handles, not native work or budget authority. Context Engine owns only explicitly migrated sources and derived state, not the originating business records or live grants. ModelOps owns model jobs and artifacts, not infrastructure or Agent execution.

Use versioned typed APIs/events, stable IDs, scoped identities and audiences, exact receipts, idempotency, explicit unknown/failure states and compatibility negotiation. Use OAuth/OIDC, OpenAPI, MCP/A2A, OpenTelemetry and AuthZEN-shaped decisions where applicable and actually verified. No shared writable database across products, no automatic permission expansion, no credential exchange in prompts and no mandatory dependency on the entire suite.

```mermaid
flowchart TD
    U[Humans and approved workloads] --> AC[Agentic Company]
    AC -->|Scoped model and tool requests| GW[AI Gateway]
    AC -->|Authorized context requests| CE[Context Engine]
    AC -->|Authorized model jobs| MO[ModelOps]
    GW --> Providers[Model providers and protocol endpoints]
    MO --> Engines[Training and serving engines]
    SF[Security Fabric] -. Policy and enforcement contracts .-> AC
    SF -. Policy and enforcement contracts .-> GW
    SF -. Policy and enforcement contracts .-> CE
    SF -. Policy and enforcement contracts .-> MO
```

All external edges are targets. Standalone products must have independent consumers. Required policy failure blocks protected actions; there is no silent fallback to a weaker profile.

## Staged separation gates

| Stage | Work | Evidence before progressing |
| --- | --- | --- |
| ECO-00 | Documentation, organization bootstrap and product boundaries | Name, ownership, access and license review; existing history preserved; concept-only public messaging |
| ECO-01 | Stabilize Company and native integration seams | P00 readiness and applicable exact-candidate checks; no duplicate native runtime |
| ECO-02 | Security Fabric and Gateway reference contracts | Existing-engine assessment, a native integration and independent consumer; conformance, failure, revocation and receipts |
| ECO-03 | Context Engine candidate | Native Memory evidence, ownership inventory, independently useful retrieval, export/import, access revocation, erasure and recovery; reviewed migration |
| ECO-04 | ModelOps candidate | Reproducible local lifecycle, dataset/weight rights, isolated resource profiles, evaluation and artifact provenance, independent serving and budget controls |
| ECO-05 | Optional unified distribution | Supported version matrix, pinned adapters, install/upgrade/rollback, isolated end-to-end fixture and component-specific failure behavior |

These stages are coordination gates, not new counted implementation cards or promised dates. Design and README work may precede runtime work. Extraction requires a stable contract, demonstrated second consumer, measurable need and reviewed migration/rollback. Keep in-process/native alternatives where appropriate.

## Organization bootstrap

Proposed GitHub namespace: `ea-agentic`; display name: EA Agentic Platform.

| Repository | Bootstrap |
| --- | --- |
| .github | Organization profile in profile/README.md |
| platform | Product architecture, compatibility and optional distribution; no second runtime |
| agentic-company | Transfer existing repository; never create a duplicate |
| security-fabric | Concept README only |
| ai-gateway | Concept README only |
| context-engine | Future concept README only |
| modelops | Future concept README only |

Before Company transfer, coordinate active work, confirm destination and ownership, GitHub App access, workflows, permissions, packages, Pages, webhooks, secrets and deployment references. Preserve commits, branches, issues and PR history. Verify exact old/new HEADs and access after transfer; update links/remotes; validate CI separately. Do not promote main or publish a release as part of this action. Existing Apache-2.0 license remains for Company; decide each new product's license before source publication. No fabricated stars, user counts, security coverage or integrations.

The [README drafts](ecosystem-readmes/README.md) are ready for review and future publication only after the repositories exist. Do not invent repository links before verifying their actual locations. This documentation change does not create, transfer or rename repositories.
