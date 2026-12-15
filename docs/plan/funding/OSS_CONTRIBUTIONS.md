# Upstream open-source contribution strategy

Priority project: [IBM MCP ContextForge](https://github.com/IBM/mcp-context-forge). Its MCP gateway, authentication, deployment and operator documentation match EA Agentic's planned interoperability and policy work. Contributions should solve upstream problems and remain useful without any funding outcome. EA Agentic's native authorization and execution remain the system of record. A gateway integration would have its own evaluated contract under the [ecosystem roadmap](../ecosystem/README.md).

## Upstream shortlist

Public issue state checked 2026-12-15 against ContextForge main commit [7e8c1a31](https://github.com/IBM/mcp-context-forge/commit/7e8c1a31afd32dc372573d57e5477f9742c8361d). Open and unassigned describe the observed tracker state. Recheck labels, activity, linked PRs and maintainer scope before working.

| Priority | Candidate | Proposed contribution and acceptance | Disposition |
| --- | --- | --- | --- |
| First | [#7544](https://github.com/IBM/mcp-context-forge/issues/7544), DCR and HTTP RFC references | One reviewable comments/docs patch after checking [RFC 7592](https://www.rfc-editor.org/rfc/rfc7592) and the current HTTP field-value standard. Verify current references at pinned source and avoid unrelated behavior edits. | Open, unassigned, no triage label at review. Check for duplicate work, then follow maintainer process. |
| Next | [#3590](https://github.com/IBM/mcp-context-forge/issues/3590), Helm PgBouncer docs | Compare current chart defaults and relevant existing deployment docs. Prepare a minimal rendered-values/configuration explanation, validate documentation and chart rendering with synthetic values. | Open, unassigned, public documentation/devops labels. Confirm the current chart path and owner before picking up. |
| Larger follow-up | [#7703](https://github.com/IBM/mcp-context-forge/issues/7703), official MCP OAuth client conformance | Scope a small maintainable portion with upstream. Use a disposable synthetic issuer, published protocol fixtures and deterministic cleanup; confirm the upstream client's accepted/no-authority behavior and record exact suite/version. | Open, unassigned, testing/OAuth labels. Maintainer agreement on scope before starting. |
| Hold | [#6564](https://github.com/IBM/mcp-context-forge/issues/6564), OAuth callback docs | Track status and any maintainer-approved documentation scope. | Triage label. Wait for upstream scope or invitation as required by its contribution rules. |
| Reserved upstream | [#5067](https://github.com/IBM/mcp-context-forge/issues/5067), Kubernetes guide | Respect existing assignment. | Assigned at review. Leave to current contributor. |

Potential next topics are a terminology/flow guide for issuer configuration, DCR and client identity; a gateway-versus-identity-provider architecture example; policy and access-management documentation distinguishing authentication, authorization and task grants; and regression checks against approved synthetic expected-denial and allowed-read fixtures. Use [ContextForge OAuth design](https://github.com/IBM/mcp-context-forge/blob/main/docs/docs/architecture/oauth-authorization-code-ui-design.md) and [configuration references](https://github.com/IBM/mcp-context-forge/blob/main/docs/docs/manage/configuration.md). Work that touches security-sensitive behavior follows upstream [private reporting guidance](https://github.com/IBM/mcp-context-forge/security/policy).

## Contribution sequence

1. Confirm unassigned, non-triage issue, recent comments, closing references and lack of an overlapping patch. For new work, use the upstream issue process before any PR. Respect maintainer scope and follow the current [contribution guide at the examined revision](https://github.com/IBM/mcp-context-forge/blob/7e8c1a31afd32dc372573d57e5477f9742c8361d/CONTRIBUTING.md).
2. Prepare one focused change in an independent local checkout using synthetic fixtures. Confirm the provider-facing or cross-project proposal has owner authorization before posting or assigning anything. Never exercise third-party or production targets.
3. Review the diff, exact test commands and results. Match current upstream PR requirements, including lint, tests and coverage or a maintainer-accepted explanation for unavailable checks. The upstream guide requires human review and DCO sign-off from the actual contributor.
4. After authorization and genuine upstream activity, record scope, issue, exact commits, test evidence, review decisions and merged date. An open PR, closed PR, assignment, internal commit or drafted idea does not count as a merged external contribution.
5. Contribute follow-up maintenance only where it serves the upstream project. Avoid duplicate PRs, unrelated refactors and metric-driven work. Keep contribution evidence separate from partnership claims.

This review records candidate selection only. No upstream assignment, comment, implementation, PR, merge or relationship was created for FUND.
