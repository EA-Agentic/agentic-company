<div align="center">

<img src="assets/readme-v3-hero.svg" alt="Security Fabric" width="100%" />

[Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Govern access without moving authority

A proposed policy and security layer for human, service and Agent identities across AI systems.

> **Architecture concept.** No installable runtime, published release or verified integration. Current Company capabilities belong to the [canonical alpha](https://github.com/EA-Agentic/company).

## Start here

- [Native governance program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md)
- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

## Architecture

<p align="center"><img src="assets/readme-v3-architecture.svg" alt="Target path: policy inputs, versioned decisions, native enforcement" width="540" /></p>

**Proposed capabilities**

- **Identity and policy:** scoped identity, access reviews, RBAC/ABAC/ReBAC, JIT and revocation.
- **Enforcement:** versioned policy, decision adapters and native enforcement points.
- **Security posture:** authorized evaluation, redaction, supply-chain scanning and auditable findings.

**Owns:** Policy revisions, distribution, decisions, enforcement evidence and security findings.

**Does not own:** Identity provider authentication, native grants, application data or an Agent's business authority. A native deny always prevails.

Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates, not integrations:** [OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) and [Guardrails AI](https://github.com/guardrails-ai/guardrails). Evaluate pinned versions, licensing, fit and failure behavior before reuse.

## Roadmap

<p align="center"><img src="assets/readme-v3-roadmap.svg" alt="Security Fabric concept stages dated 16 December 2026; release dates TBD" width="540" /></p>

**Plan snapshot: 16 December 2026.** Map existing native controls and threat model; qualify policy contracts with two consumers; expand security posture only with evidence.

**Qualification and rollback:** GOV-01–07 mapping, actual invocation authorization, negative/revocation/outage/rollback tests. Required external policy fails closed; rollback never revives revoked access.

## Contributing

- **Report a reproducible issue or propose a contract:** [Company issues](https://github.com/EA-Agentic/company/issues) and [contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md).
- **Review integration boundaries:** [contract specifications](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [product ownership](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md).
- **Report sensitive issues privately:** [security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md).

No partnership, funding or production readiness is asserted. Concept documentation has no separately approved source license or implementation release.

[EA Agentic](https://github.com/EA-Agentic) · [Canonical roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · [Previous detailed README](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/security-fabric/README.md)
