<div align="center">

<img src="assets/hero.svg" alt="AI Gateway — Governed connectivity for models, tools and agents." width="100%" />

[EA Agentic Platform](https://github.com/EA-Agentic/platform) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing-and-collaboration)

</div>

# AI Gateway

**Governed connectivity for models, tools and agents.**

Part of **EA Agentic Platform** — a self-hosted, provider-independent, open-source ecosystem vision.

> **Current status:** Architecture and documentation only; no deployed gateway or verified interoperability. This describes target capabilities, not available software, verified interoperability or production readiness.

## Vision and mission

Connect and route AI and agentic systems through scoped, independently usable infrastructure. Provider and endpoint configurations, route revisions, protocol catalog, key references, gateway quotas, request/transport receipts and observed usage.

## Problem statement

Fragmented systems can obscure ownership, provenance, lifecycle and authority. Route selection is not permission. Owns only the gateway's transport state, never native Agent execution, task status, budget reservation or IdP. The goal is to reuse proven components and make boundaries explicit rather than create a distributed monolith.

## Architecture

<img src="assets/architecture.svg" alt="AI Gateway conceptual architecture" width="100%" />

Route selection is not permission. Owns only the gateway's transport state, never native Agent execution, task status, budget reservation or IdP. Verify audience, endpoint allowlist, actual tool invocation and network/egress policy; credential store references only; enforce quota before dispatch.

## Feature architecture (target)

- LLM, MCP and A2A gateway; protocol interoperability and capability/version negotiation
- Provider management, model routing, load balancing, virtual keys, quotas and rate limits
- Tool and MCP registry, Virtual MCP, connectivity management and endpoint credential references
- Usage accounting, streaming/cancellation, correlation and gateway observability; Security Fabric adapters

## Product boundaries and native integrations

Provider and endpoint configurations, route revisions, protocol catalog, key references, gateway quotas, request/transport receipts and observed usage. One or more qualified model/tool endpoints; standalone clients; optional Security Fabric; no mandatory Company, Memory or Model Engine. Company has configured model profiles, native registry/scoped grants and bounded MCP/interoperability development; existing native work stays under its own cards. Reference candidates: [LiteLLM](https://github.com/BerriAI/litellm), [ContextForge](https://github.com/IBM/mcp-context-forge), [agentgateway](https://agentgateway.dev/). All external integrations are proposed and require qualification.

## Roadmap

1. Assess existing engines and freeze provider/protocol contracts.
2. Qualify one model endpoint and one scoped MCP read with observable receipts.
3. Add A2A, routing/accounting and optional Security Fabric after conformance.

Separation gate: Independent client + Company integration; version-pinned provider and MCP read; A2A only after conformance; timeout/unknown/retry, quota and isolation receipts. Rollback: Restore compatible route revision and drain in-flight work; preserve receipts; ambiguous sends remain unknown, no automatic replay of effects.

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
