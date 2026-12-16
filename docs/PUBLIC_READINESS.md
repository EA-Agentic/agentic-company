# Public readiness

> **Alpha development candidate; not a qualified release.** For the active candidate use the [develop branch](https://github.com/EA-Agentic/company/tree/develop) with matching setup instructions. Source inspection at [b20741919581](https://github.com/EA-Agentic/company/commit/b207419195811dc0871a9f05f49e8ba86ac37a39) on 2026-12-16. Historical acceptance is recorded separately in the [canonical task ledgers](plan/PROGRAM_ROADMAP.md). No new runtime tests or release acceptance are claimed by this document.

## Supported development scope

| Area | Available in the active alpha source | Qualification still required |
| --- | --- | --- |
| Local workspace | Self-hosted Local Compose profile for one trusted operator; synthetic first-workspace example can be used without a model key. | Exact local candidate and complete user journeys; not a multi-tenant production deployment. |
| Identity | OIDC sessions, self-service revocation, Workspace roles, admin grants and audit history. Subject-bound one-time invitations have finite expiry, current membership authority and hashed secret storage; no outbound invitation delivery or email matching. See [architecture](ARCHITECTURE.md). | Real IdP and tenant scope, invitation lifecycle and directory policies; review the [scoped identity evidence](acceptance/IDENTITY.md). |
| Native work and evidence | Workspaces, Projects, Agents, Tasks, Mission contracts and bounded native execution, with separately tracked model state and business state. Review artifacts against exact revisions. | Complete delivery and recovery journeys; no blanket claim of autonomous work or arbitrary external execution. |
| Model calls | Reviewed model profiles, capacity, price and finite reservations; native model-call receipt and operations diagnostics. | Actual provider/model compatibility and all enabled paths, including retained direct planner/patch paths; no paid or live calls without authorization. |
| MCP | Operator-approved discovery, a deliberately bounded argument-free remote read subset, and grant-scoped inbound native service/virtual gateway JSON paths. | Broader protocol and OAuth/OIDC interoperability, credentials, streaming, arbitrary tool arguments and mutation are not established. See [MCP catalog](MCP_CATALOG.md), [scoped read](MCP_READ_OPERATION.md), and [MCP SDK evidence](acceptance/assets/mcp-sdk/README.md). |
| Observability | Scoped Run trace, budget/queue diagnostics, security audit and optional redacted HTTP route-template/status/latency/request-ID logs. | Generalized OpenTelemetry/Prometheus integration, alerting, retention/capacity and all durable protocol/release receipt correlation are not established. See [operations](OPERATIONS.md). |
| Private deployment | Experimental OIDC server Compose profile, backup/restore, process roles and exact-revision upgrade tooling. | Exact integrated install/upgrade/rollback, role isolation, key/credential rotation, real-provider behavior and recovery evidence. See [upgrade packet](UPGRADE_RELEASE_PACKET.md). |

## Evidence and operator boundary

The [native MCP read receipt](acceptance/assets/mcp-sdk/native-read.md) documents a 32-case disposable SQLite revalidation (zero skips) at its own pinned revision; the [SDK receipt](acceptance/assets/mcp-sdk/README.md) covers the official Python SDK with a synthetic issuer on loopback. Neither is a blanket compatibility result. The [release candidate record](acceptance/release-candidate.md) defines the typed exact-source evidence needed for release; historical evidence does not automatically transfer to another source tree.

Before using private or live data, verify credential revocation/rotation, tenant isolation, egress denial, backup/restore, dependency and image provenance, quotas, actual support matrix and operational alerts. For a first local review, create or open a synthetic workspace, find a work item, inspect its evidence and return to Work using keyboard and narrow screen. In isolated OIDC mode confirm viewer denial and administrator scope using distinct test accounts. Keep secrets, private backups, actual provider keys and private reports outside Git.

See the [capability inventory](FEATURES.md), [deployment guide](DEPLOYMENT.md), [candidate user journeys](USER_JOURNEYS.md), [operations](OPERATIONS.md) and [P0 readiness assessment](plan/PRODUCT_READINESS_P0.md). Product acceptance and release are independent of public documentation and assistance-program preparation.
