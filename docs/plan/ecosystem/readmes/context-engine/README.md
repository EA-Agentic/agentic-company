<div align="center">

<img src="assets/hero.svg" alt="Context Engine — Retrieve context with provenance." width="100%" />

[EA Agentic](https://github.com/EA-Agentic) · [Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Context Engine

**Retrieve context with provenance.** Scoped memory, retrieval and context lifecycle. Part of the EA Agentic ecosystem.

> **Status: future product concept.** This repository documents the intended product. It has no installable runtime, published release or verified integration. Current Company capabilities belong to the canonical native application.

## Start here

Start with the [native Memory program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md) and [architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md). Propose a scoped retrieval, provenance, deletion or consumer-contract fixture. Native Memory qualification precedes extraction.

## Problem and direction

Long-lived Agent systems need reusable context that respects source authority, visibility, freshness and deletion rather than an unbounded shared memory store.

## Architecture

<img src="assets/architecture.svg" alt="Context Engine proposed conceptual architecture; Memory cannot confer permission." width="100%" />

| Target capability | Intended scope |
| --- | --- |
| Memory lifecycle | Episodic, semantic and procedural memory; source revisions, retention and forgetting |
| Retrieval | Hybrid retrieval, RAG, graph and temporal context candidates |
| Context engineering | Versioned context compilation, token limits, provenance and reauthorization |

**Owns:** Explicitly migrated source copies, scoped memory entries, versions, indexes, manifests and lifecycle evidence.

**Does not own:** Origin business state, current grants, Agent execution, cost authority or permission to expose derived data.

Memory cannot confer permission. Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates (not integrations):** [Native Memory program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md) (Hindsight, Mem0, Zep/Graphiti, Letta, Cognee and GBrain research). Evaluate exact versions, licenses, fit and failure behavior before reuse.

## Roadmap

1. Complete native Memory contracts and independent acceptance.
2. Prove interoperable context API, portable export/import and a second consumer.
3. Extract only with authority, deletion, recovery and migration evidence.

**Separation gate:** Native Memory evidence; scoped hybrid retrieval and quality measures; independent consumer; access revocation, derived disclosure, export/import, erasure and recovery. **Rollback:** Return reads to native profile only if current grants, revisions and tombstones are synchronized; reconcile writes and preserve deletion; no resurrection of erased data.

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
