<div align="center">

<img src="assets/readme-v3-hero.svg" alt="AI Gateway" width="100%" />

[Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Connect models, tools and agents

A proposed transport boundary for configurable model endpoints, MCP tools and future A2A adapters. Keep execution authority in the consuming application.

> **Architecture concept.** No installable runtime, published release or verified integration. Current Company capabilities belong to the [canonical alpha](https://github.com/EA-Agentic/company).

## Start here

- [Native bounded MCP read](https://github.com/EA-Agentic/company/blob/develop/docs/MCP_READ_OPERATION.md)
- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

## Architecture

<p align="center"><img src="assets/readme-v3-architecture.svg" alt="Target path: model/tool endpoints, versioned route selection and transport receipts" width="540" /></p>

**Proposed capabilities**

- **Models:** versioned endpoints, streaming, route profiles, quotas and usage.
- **Tools and protocols:** scoped catalog, capability negotiation and target LLM/MCP/A2A adapters.
- **Evidence:** correlated transport receipts, timeout and unknown-outcome handling.

**Owns:** Endpoints, route/profile revisions, capability catalogs, key references and transport receipts.

**Does not own:** Application grants, business state, identity or final effect authority. Routing is not authorization.

Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates, not integrations:** [LiteLLM](https://github.com/BerriAI/litellm), [IBM ContextForge](https://github.com/IBM/mcp-context-forge) and [agentgateway](https://agentgateway.dev/). Evaluate pinned versions, licensing, fit and failure behavior before reuse.

## Roadmap

<p align="center"><img src="assets/readme-v3-roadmap.svg" alt="AI Gateway concept stages dated 16 December 2026; release dates TBD" width="540" /></p>

**Plan snapshot: 16 December 2026.** Assess engines and freeze contracts; qualify one model endpoint and scoped MCP read; add A2A/routing only after conformance.

**Qualification and rollback:** Independent client + Company consumer, pinned model and MCP read, timeout/unknown/retry, quota and isolation receipts. Roll back compatible route revisions and drain; ambiguous sends remain unknown.

## Contributing

- **Report a reproducible issue or propose a contract:** [Company issues](https://github.com/EA-Agentic/company/issues) and [contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md).
- **Review integration boundaries:** [contract specifications](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [product ownership](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md).
- **Report sensitive issues privately:** [security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md).

No partnership, funding or production readiness is asserted. Concept documentation has no separately approved source license or implementation release.

[EA Agentic](https://github.com/EA-Agentic) · [Canonical roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · [Previous detailed README](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/gateway/README.md)
