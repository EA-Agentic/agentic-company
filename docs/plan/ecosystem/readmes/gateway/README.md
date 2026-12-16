<div align="center">

<img src="assets/hero.svg" alt="AI Gateway — Connect models, tools and agents." width="100%" />

[EA Agentic](https://github.com/EA-Agentic) · [Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# AI Gateway

**Connect models, tools and agents.** Versioned connectivity and observable routing. Part of the EA Agentic ecosystem.

> **Status: architecture concept.** This repository documents the intended product. It has no installable runtime, published release or verified integration. Current Company capabilities belong to the canonical native application.

## Start here

Start with [Company's bounded MCP read operation](https://github.com/EA-Agentic/company/blob/develop/docs/MCP_READ_OPERATION.md), [reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md) and the [architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md). These describe native evidence or evaluation plans, not an installed Gateway. Use the contribution path below for a scoped adapter proposal.

## Problem and direction

Applications need a consistent transport boundary for model and tool endpoints without moving their execution authority into a proxy.

## Architecture

<img src="assets/architecture.svg" alt="AI Gateway proposed conceptual architecture; Route selection is not authorization." width="100%" />

| Target capability | Intended scope |
| --- | --- |
| Model connections | Provider endpoints, routing, streaming, quotas and usage |
| Protocol connectivity | LLM, MCP and A2A target adapters; tool catalog and capability negotiation |
| Transport evidence | Request/receipt correlation, timeout and unknown-outcome handling |

**Owns:** Endpoints, route and profile revisions, capability catalogs, key references and transport receipts.

**Does not own:** Application grants, business task state, identity provider, budget reservations or final effect authority.

Route selection is not authorization. Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates (not integrations):** [LiteLLM](https://github.com/BerriAI/litellm), [ContextForge](https://github.com/IBM/mcp-context-forge), [agentgateway](https://agentgateway.dev/). Evaluate exact versions, licenses, fit and failure behavior before reuse.

## Roadmap

1. Assess existing engines and freeze provider/protocol contracts.
2. Qualify one model endpoint and one scoped MCP read with observable receipts.
3. Add A2A, routing/accounting and optional Security Fabric after conformance.

**Separation gate:** Independent client + Company integration; version-pinned provider and MCP read; A2A only after conformance; timeout/unknown/retry, quota and isolation receipts. **Rollback:** Restore compatible route revision and drain in-flight work; preserve receipts; ambiguous sends remain unknown, no automatic replay of effects.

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
