# Ecosystem target architecture

Architecture and documentation track. All companion capabilities and connections are targets, not implemented, accepted or deployed. Company remains the native authority. Each product has independently useful consumers, its own versioned API, owned persistence, configuration and deployment/recovery. Integration uses explicit optional adapters. Default to modular in-process code until isolation, scale, lifecycle or independent consumers justify extraction. Avoid a distributed monolith, premature microservices, shared writable databases, duplicate identity, execution, policy, memory, gateway and domain state.

![Ecosystem target — optional integrations](assets/ecosystem.svg)

```mermaid
flowchart TD
    U[Humans and approved workloads] --> C[Agentic Company]
    C -. scoped model and tool requests .-> G[AI Gateway]
    C -. authorized context .-> K[Context Engine]
    C -. scoped model jobs .-> M[Model Engine]
    G --> P[Provider and protocol endpoints]
    M --> T[Training and serving engines]
    S[Security Fabric] -. policy and enforcement contracts .-> C
    S -. policy and enforcement contracts .-> G
    S -. policy and enforcement contracts .-> K
    S -. policy and enforcement contracts .-> M
    G -. optional serving endpoint .-> M
```

All external edges are target contracts, not dependency requirements. Other approved clients can use any product independently.

## Authority composition

An authenticated principal, trusted scope and live resource state are resolved by the owning service. Each native PEP checks the action, target, revision, approval and budget where applicable. When an external policy is required by explicit profile, native allow AND valid external allow AND obligations must hold. Unknown, stale, unavailable, malformed or denied decisions block the action; no automatic weaker profile. Models and Agents cannot grant credentials, activate policies, approve their own effects or confer permissions. A gateway response, model answer or derived memory is evidence/data, not permission.

## Deployment and operations

Separate configuration and secrets references; explicit profile selection; scoped service identity; supported version matrix. No cross-product shared database writes or distributed transaction coupling. Local transactions and durable outbox/inbox plus idempotent handlers handle integration; eventual consistency never substitutes for live authorization. Each product reports readiness, dependency and degradation explicitly. Audit telemetry is correlated but not itself an authoritative receipt. Rollback uses reviewed configuration and compatible APIs; irreversible effects and revocation remain recorded. Platform publishes documentation and optional install overlays only after independent qualification.

See [product ownership](PRODUCT_BOUNDARIES.md), [contracts](INTEGRATION_CONTRACTS.md) and [migration](MIGRATION_PLAN.md).
