# Agentic Company — master development program

> **Canonical repository:** [EA-Agentic/company](https://github.com/EA-Agentic/company). The earlier organization bootstrap is historical.

> **Product direction update — 2026-12-14:** Read [Workrooms and capability composition](WORKROOMS.md) before interpreting P09–P11. Workrooms are composed experiences; reusable domain modules own capabilities. The original App/Studio package descriptions and machine catalog below remain the baseline until scoped contract reconciliation; do not activate conflicting packets. No gate, dependency, runtime or acceptance is changed by this documentation update.

Owner direction recorded 2026-12-14. This is the coordination plan above the existing M0–M9 program, Native Memory and Product Design. It records the new architecture direction discussed with the owner and authorizes Codex to carry the complete development program forward using the staged scope below. It is not a claim that any new feature has been implemented, tested or released.

## Supplemental governance workstream

The owner also requests [centralized policy and access management](GOVERNANCE.md): native enforcement, a reusable decision contract, policy administration and optional independent control-plane deployment. GOV-01–07 are planning packages, not accepted cards or a new counted master phase. Reconcile dependencies with P00 and relevant expansion packages before implementation. No external service or repository is mandatory.

## Platform ecosystem direction

See [EA Agentic Platform ecosystem and separation roadmap](../ecosystem/README.md) for product boundaries, organization bootstrap and conditional extraction of Security Fabric, AI Gateway, Context Engine and Model Engine. The [original proposal](ECOSYSTEM.md) is retained with a refinement note. Preserve native P00 and all existing contracts; no standalone runtime is authorized by repository documentation.

The [FUND program](../funding/README.md) coordinates funding and open-source support for this ecosystem. It is an independent research and readiness workstream with its own progress ledger and external approval boundary.

## Start here

- [Phase roadmap and implementation packages](ROADMAP.md)
- [Core, Application Platform and Studio architecture](ARCHITECTURE.md)
- [Codex execution assignment](CODEX_HANDOFF.md)
- [Execution packet template](WORK_PACKET.md)
- [Machine-readable phase catalog](master-program.json) and [master progress record](master-progress.json)

Existing authoritative programs:

- [Original M0–M9](../PROGRAM_ROADMAP.md), [canonical mapping](../program.json), [core ledger](../progress.json), [extension ledger](../program-progress.json).
- [Native Memory](../memory/README.md): 80 development cards and 14 gates.
- [Product Design](../../design/next/README.md): 64 development cards and 12 gates.

The new phase namespace is MASTER-P00 through MASTER-P11. Existing P0–P6, E0–E5, M0–M9, MEM and DSN identifiers and evidence remain unchanged. The 55 new work packages are high-level decomposition for the nine expansion phases, not 55 newly finished cards or an already frozen source backlog. Codex must audit overlap and freeze dependency-ready source cards for each package. Do not sum overlapping canonical and supplemental denominators.

## Owner assignment and precedence

For this temporary master-program assignment, Codex owns production development, architecture implementation, tests, validation, builds, isolated environment/recovery, Git branches/PRs/merges and documentation. ChatGPT performs subsequent independent review of the actual integrated source and evidence. This overrides the previous ChatGPT-source/Codex-test split only for this assignment, not all other projects or historical records.

1. Complete MASTER-P00 first. Follow its current canonical card dependencies and correct production-source gaps, rather than trying to reach a numerical coverage target.
2. The owner now requests the complete staged roadmap be carried forward. The earlier pause of the Memory and Design supplemental programs is lifted conditionally for this assignment after the P00 readiness boundary below; their recorded prior state and acceptance remain historical. Do not activate production expansion before that boundary.
3. After P00, execute dependency-ready phases/packages. Design work or planning that has no production effect may prepare the next phase while blocked. Design references still need the existing concrete shared-reference freeze and owner visual acceptance remains separate.
4. If genuine external-only evidence is unavailable, record its blocker, scope and exact candidate. Advance only independent work whose security/implementation dependencies are established; do not relabel an unverified gate as accepted or bypass a safety dependency. No repeat generic permission questions for ordinary in-scope development.

P00 readiness for downstream implementation: all canonical implementation-bearing requirements have real integrated source; known in-scope production gaps are closed; applicable unit, database, integration, browser, migration, role, build and documentation checks have passed at an identified exact candidate or a documented dependency-specific external-only blocker remains. Any failed safety or correctness requirement blocks dependent implementation. A final live-provider/human/release gate may remain externally unverified without forcing unrelated future source development to stop, but P00 acceptance/release readiness stays incomplete. Record the transition with exact source tree, matrix, gate results and blockers before merging downstream source. Never weaken a prerequisite gate to advance the roadmap.

No main promotion, production release/deployment, unapproved paid model/image calls, external mutation, real credential changes or public executable marketplace. Preserve existing native architecture and security decisions. New high-impact scope changes require recorded decisions and, where they cross those boundaries, explicit owner approval.

## Recorded baseline, not a live dashboard

Inspected develop: [2e3c625](https://github.com/ehsanasadi72/agentic-company/commit/2e3c625dee3edfad866d97d7f0147057dcab2cb6), tree `b97cfe9a3e83d324e3ed94d606750bf9a0e1cf47`.

| Measure | Observed value |
|---|---:|
| Canonical cards | 171 |
| Accepted | 57/171 (33.3%) |
| Started or accepted | 156/171 (91.2%) |
| Actual source completion | Not established by these counts |
| New master expansion packages | 55 planned |
| Native Memory | Existing supplemental ledger; all new implementation entries remain subject to its own evidence |
| Product Design | Existing supplemental ledger; planning is not implementation |

Recompute from the live branch each time. The old 90.6% and subsequent snapshots were card-start coverage, not percent of finished code. Keep planning, source integration, independent acceptance and release readiness separate. No aggregate percentage across twelve phases is justified until scopes, overlaps and child-card denominators are reconciled.

## Implementation principles

Core owns Agent identity, work, permission, budgets, context, receipts and authoritative decisions. Application Platform provides installation/SDK/registry contracts; Studio Framework provides reusable presentation and safe declarative composition; each Studio owns domain-specific logic and data. A Studio can be separately deployed and versioned, but need not have its own Agent runtime, memory engine, model gateway, user directory or orchestration system. Start with one vertical slice, then extract reuse proven by a second app; do not force microservices or new repositories ahead of working boundaries.

Use the current repository as the initial source authority. Any new repo/package is an explicit versioned integration boundary, with recorded ownership, build/deployment, dependency and compatibility contract. Do not create or publish external repos or packages just to make the architecture look complete. Existing intentional deferrals remain in force unless a later explicit bounded work packet and reviewed security decision authorize the specific capability.
