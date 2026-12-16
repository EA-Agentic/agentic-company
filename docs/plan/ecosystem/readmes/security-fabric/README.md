<div align="center">

<img src="assets/hero.svg" alt="Security Fabric — Govern access and enforce policy." width="100%" />

[EA Agentic](https://github.com/EA-Agentic) · [Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Security Fabric

**Govern access and enforce policy.** Deterministic checks and inspectable decisions. Part of the EA Agentic ecosystem.

> **Status: architecture concept.** This repository documents the intended product. It has no installable runtime, published release or verified integration. Current Company capabilities belong to the canonical native application.

## Start here

Start with [native governance program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md), [reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md) and the [architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md). Propose a policy or negative-path fixture without expanding native grants; this concept has no standalone enforcement runtime.

## Problem and direction

AI applications need explicit decision and enforcement boundaries across human, service and Agent identities without replacing existing identity or resource owners.

## Architecture

<img src="assets/architecture.svg" alt="Security Fabric proposed conceptual architecture; A native deny always prevails." width="100%" />

| Target capability | Intended scope |
| --- | --- |
| Identity and policy | Scoped identity, access reviews, RBAC/ABAC/ReBAC, JIT and revocation |
| Enforcement | Versioned policy bundles, decision adapters and native PEPs |
| Security posture | Authorized evaluation, redaction, supply-chain scanning and auditable findings |

**Owns:** Policy revisions and distribution, decision and enforcement evidence, security findings and review workflow.

**Does not own:** Identity provider authentication, native grants, application data or an Agent's business authority.

A native deny always prevails. Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates (not integrations):** [OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails), [Guardrails AI](https://github.com/guardrails-ai/guardrails). Evaluate exact versions, licenses, fit and failure behavior before reuse.

## Roadmap

1. Map existing native controls and threat model; compare engines.
2. Freeze authorization contract; qualify first native PEP and independent gateway.
3. Add governed security posture/evaluation and independent deployment after evidence.

**Separation gate:** GOV-01–07 mapping; two independently governed consumers; actual invocation auth, negative/revocation/outage/rollback tests; versioned policy and audit; license/security review. **Rollback:** Reviewed previous compatible policy bundle; never revive revoked access, restore unsafe credentials or undo effects. Required external policy fails closed.

## Ecosystem

| Product | Responsibility | Status |
| --- | --- | --- |
| [Agentic Company](https://github.com/EA-Agentic/company) | Native work, identities, Agents, reviews and evidence | Alpha; see exact candidate |
| [AI Gateway](https://github.com/EA-Agentic/gateway) | Model, tool and protocol connectivity | Architecture concept |
| [Security Fabric](https://github.com/EA-Agentic/security-fabric) | Policy, access and security evidence | Architecture concept |
| [Context Engine](https://github.com/EA-Agentic/context-engine) | Governed context and memory lifecycle | Future concept |
| [Model Engine](https://github.com/EA-Agentic/model-engine) | Dataset, training, evaluation and serving lifecycle | Future concept |

## Contributing

Start with the [canonical ecosystem program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/README.md), [proposed contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [Company contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md). Use the [canonical issue tracker](https://github.com/EA-Agentic/company/issues) for a scoped proposal with source, ownership, failure cases and verification requirements. Do not expose credentials or private deployment information; use the [canonical security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md) for sensitive reports.

No sponsor, funding, partnership or production readiness is asserted. This repository publishes design documentation; a separate source license and implementation release require review.

[Brand and public presentation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/README.md) · [Public project readiness](https://github.com/EA-Agentic/company/blob/develop/docs/plan/funding/READINESS.md)
