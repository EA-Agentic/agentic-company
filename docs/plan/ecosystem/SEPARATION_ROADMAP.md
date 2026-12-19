# Separation roadmap — ECO-00–05

> The owner-authorized canonical repository transfer is recorded in [Integration Record](INTEGRATION_RECORD.md). ECO-01 still depends on P00 readiness and exact Company evidence.

Preserve identifiers and gate ordering from [master/ECOSYSTEM.md](../master/ECOSYSTEM.md). These are coordination stages, not counted implementation cards. P00 readiness and existing dependencies control production implementation. Planning can proceed without changing the original ledgers.

| Stage | Work packet | Exit evidence | Current status |
|---|---|---|---|
| ECO-00 | Source-of-truth docs, verified organization, concept README, branding, license and publication decision | Canonical PR, verified destination commits, rendered/link review, explicit no-runtime claims, license and ownership review | [Eight published guides](INTEGRATION_RECORD.md#roadmap-publication-on-2026-12-19) verified by source readback. Local render and Markdown target checks complete. GitHub visual, license and ownership review remain open |
| ECO-01 | Stabilize Company and native integration seams | P00 readiness; exact candidate; port inventories, native profile and negative tests | Planned |
| ECO-02 | Security Fabric and Gateway reference contracts | Existing-engine assessment, one native and one independent consumer, conformance, failure, revocation and receipts | Planned |
| ECO-03 | Context Engine candidate | Native Memory evidence, independent useful retrieval, ownership inventory, export/import, revocation, erasure, recovery and reviewed cutover | Planned |
| ECO-04 | Model Engine candidate | Local dataset-to-serving reproducibility, rights/digests, evaluation, isolation, independent serving and budget controls | Planned |
| ECO-05 | Optional unified distribution | Supported versions, independent install/upgrade/rollback, isolated end-to-end fixture and partial failure handling | Planned |

For each extraction, freeze source paths, locks, dependencies, contract versions, owner, migration/rollback and evidence before implementation. Demonstrate a second consumer and measurable need. Prefer an adapter or library to a service where appropriate. No automatic transfer of Company. Document deviations as proposed ADRs. See [boundary criteria](PRODUCT_BOUNDARIES.md) and [migration](MIGRATION_PLAN.md).
