<div align="center">

<img src="assets/hero.svg" alt="Security Fabric — Trust enforced at every boundary." width="100%" />

[EA Agentic Platform](https://github.com/EA-Agentic/platform) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing-and-collaboration)

</div>

# Security Fabric

**Trust enforced at every boundary.**

Part of **EA Agentic Platform** — a self-hosted, provider-independent, open-source ecosystem vision.

> **Current status:** Architecture and documentation only; no runtime or verified security coverage. This describes target capabilities, not available software, verified interoperability or production readiness.

## Vision and mission

Secure and govern AI and agentic systems through scoped, independently usable infrastructure. Policy revisions, distributions, security findings, decision and enforcement evidence, review workflows. IdP owns authentication; native applications own grants and resource authority.

## Problem statement

Fragmented systems can obscure ownership, provenance, lifecycle and authority. Policy Control Plane is one subsystem, not the whole product. Deterministic PEPs enforce policy at action boundaries; model/Agent decisions cannot confer authority. The goal is to reuse proven components and make boundaries explicit rather than create a distributed monolith.

## Architecture

<img src="assets/architecture.svg" alt="Security Fabric conceptual architecture" width="100%" />

Policy Control Plane is one subsystem, not the whole product. Deterministic PEPs enforce policy at action boundaries; model/Agent decisions cannot confer authority. Native deny and required deterministic checks prevail. Reject stale, forged, unknown or missing decisions; redaction and separation of duties; authorized lab evaluation only.

## Feature architecture (target)

- Centralized policy and access management; AI and non-human identity; RBAC, ABAC, ReBAC and JIT access
- Policy Control Plane (PAP/PDP/PIP/PEP); versioned bundles, access reviews and revocation
- Runtime and Agent security; MCP/A2A and model security; prompt injection defense and guardrails
- Data security/DLP; secrets integration; AI supply-chain scanning; sandbox security
- Security evaluation and authorized red teaming; threat detection, posture, audit, compliance and governance

## Product boundaries and native integrations

Policy revisions, distributions, security findings, decision and enforcement evidence, review workflows. IdP owns authentication; native applications own grants and resource authority. Existing OIDC/IdP, policy engines and scanners; standalone consumers can use supported PEPs without Company. Company has native permissions, constitution, scope, grants, audit/evidence and approval mechanisms; GOV-01–07 is a proposed workstream, not standalone Security Fabric. Reference candidates: [OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails), [Guardrails AI](https://github.com/guardrails-ai/guardrails). All external integrations are proposed and require qualification.

## Roadmap

1. Map existing native controls and threat model; compare engines.
2. Freeze authorization contract; qualify first native PEP and independent gateway.
3. Add governed security posture/evaluation and independent deployment after evidence.

Separation gate: GOV-01–07 mapping; two independently governed consumers; actual invocation auth, negative/revocation/outage/rollback tests; versioned policy and audit; license/security review. Rollback: Reviewed previous compatible policy bundle; never revive revoked access, restore unsafe credentials or undo effects. Required external policy fails closed.

## Ecosystem relationship

| Product | Mission | Current status |
|---|---|---|
| [Agentic Company](https://github.com/EA-Agentic/company) | Build and run | Namespace pointer; canonical alpha |
| [Security Fabric](https://github.com/EA-Agentic/security-fabric) | Secure and govern | Concept only |
| [AI Gateway](https://github.com/EA-Agentic/gateway) | Connect and route | Concept only |
| [Context Engine](https://github.com/EA-Agentic/context-engine) | Remember and reason | Concept only |
| [Model Engine](https://github.com/EA-Agentic/model-engine) | Train and evolve | Concept only |

Each product is intended to be useful independently. Native integrations use versioned APIs/events, scoped identities, telemetry and explicit compatible profiles. No shared writable database or mandatory dependency on every product.

## Contributing and collaboration

Review the [canonical ecosystem plan](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/README.md), [integration contracts](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [separation roadmap](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md). Propose focused changes with a source-backed design, ownership, failure/security and migration considerations. This namespace does not create a new development backlog. No partnership, funding, release or validated integration is claimed. New source licensing must be recorded before implementation publication.
