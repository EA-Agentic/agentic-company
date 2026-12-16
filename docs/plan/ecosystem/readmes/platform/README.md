<div align="center">

<img src="assets/readme-v3-hero.svg" alt="EA Agentic Platform — coordination" width="100%" />

[Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Coordinate independent AI infrastructure

Platform documents how the EA Agentic projects can interoperate through stable, reviewed contracts.

> **Coordination documentation.** This is not a deployed runtime, installer, or sixth product. [Company](https://github.com/EA-Agentic/company) is the existing Apache-2.0 alpha; companion products remain concepts.

## Start here

- [Ecosystem architecture](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/ARCHITECTURE.md) — the intended topology.
- [Product boundaries](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md) — ownership and extraction gates.
- [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) — proposed compatibility and failure rules.
- [Company alpha walkthrough](https://github.com/EA-Agentic/company/blob/develop/docs/WORKSPACE.md) — try the actual application.

## Architecture

<p align="center"><img src="assets/readme-v3-contracts.svg" alt="Optional target interfaces and independent ownership; Platform coordinates compatibility only" width="540" /></p>


Products own their own data and authority. Versioned contracts are optional; credentials, grants, budget, lifecycle and evidence remain with their authoritative owners. No shared writable database or duplicate runtime.

<p align="center"><img src="assets/readme-v3-architecture.svg" alt="Company alpha versus Gateway, Security Fabric, Context Engine and Model Engine concepts" width="540" /></p>


## Portfolio

- **[Agentic Company](https://github.com/EA-Agentic/company)** — Alpha. Self-hosted workspace for scoped Agent work and reviewed evidence.
- **[AI Gateway](https://github.com/EA-Agentic/gateway)** — Architecture concept. Model, tool and protocol connectivity.
- **[Security Fabric](https://github.com/EA-Agentic/security-fabric)** — Architecture concept. Policy, access and security evidence.
- **[Context Engine](https://github.com/EA-Agentic/context-engine)** — Future concept. Scoped memory and context lifecycle.
- **[Model Engine](https://github.com/EA-Agentic/model-engine)** — Future concept. Reproducible model lifecycle.

## Roadmap

<p align="center"><img src="assets/readme-v3-roadmap.svg" alt="ECO compatibility gates: source documentation, native seams, reference contracts, candidate qualification and optional distribution" width="540" /></p>


**Plan snapshot: 16 December 2026.** Every extraction needs independent usefulness, verified failure behavior, upgrade/rollback and exact evidence. No calendar release date is committed. [ECO-00–05 qualification roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md).

## Contributing

- **Report a reproducible issue or propose a contract:** [Company issues](https://github.com/EA-Agentic/company/issues) and [contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md).
- **Review integration boundaries:** [contract specifications](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [product ownership](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md).
- **Report sensitive issues privately:** [security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md).

No partnership, funding or production readiness is asserted. Concept documentation has no separately approved source license or implementation release.

[EA Agentic](https://github.com/EA-Agentic) · [Canonical roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · [Previous detailed README](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/platform/README.md)
