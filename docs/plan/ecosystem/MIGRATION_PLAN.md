# Migration and rollback plan (proposed)

> The owner-authorized GitHub repository transfer is now verified in [Integration Record](INTEGRATION_RECORD.md). This does not activate separation of any runtime or data store.

Do not migrate source, records, credentials or runtime in ECO-00. No rewrite of native memory. A later extraction must prove benefit, stable contracts, an independent consumer and reviewed data ownership.

## Sequence

1. Inventory source rows, IDs, origin/revision, grants, data classification, retention/deletion, config/secret references and downstream consumers. Freeze contract/version, migration scope and owner; obtain an approved backup/restore rehearsal.
2. Add compatible native adapter and explicit profile; keep native owner unchanged. Export bounded versioned snapshots with checksums, lineage, policy and tombstones. Reject mismatches and never transfer raw secrets in Git or logs.
3. Import into isolated candidate, reconcile row/record digests, identity, authorization, projections and retention. Use synthetic fixtures first, shadow reads/decisions with no duplicated effects. Test independent install and failure.
4. Review acceptance, supported version matrix, operational SLOs, security and rollback. During controlled cutover drain/fence writers, reconcile deltas and switch a single authoritative writer. Preserve stable IDs and audit. Do not switch required policy to optional on outage.
5. Monitor scoped parity, errors, latency, revocation and data lifecycle. Roll back by reviewed profile and compatible schema only after reconciling changes. Irreversible effects, costs, revocations and erasures cannot be undone. Retire old projections only after retention and owner review.

## Per product

- **Agentic Company:** Keep all existing rows and configuration in place. If a separate adapter becomes necessary, introduce versioned config revisions and explicit scope mapping; no repository transfer or source copy. Rollback: Disable a newly configured optional adapter by reviewed configuration; preserve queued work, cost, revocation and receipts; required-policy failure blocks protected work.
- **Security Fabric:** Do not move native grants; import only reviewed policy/config snapshots and findings with provenance; validate issuer/subject and policy IDs; shadow before enforcement; explicit profile promotion. Rollback: Reviewed previous compatible policy bundle; never revive revoked access, restore unsafe credentials or undo effects. Required external policy fails closed.
- **AI Gateway:** Inventory current endpoint identities, credential references, provider limits and receipts; import reviewed routes with tenant mapping; shadow routing; no plaintext key migration or double accounting. Rollback: Restore compatible route revision and drain in-flight work; preserve receipts; ambiguous sends remain unknown, no automatic replay of effects.
- **Context Engine:** Inventory source/revision/grant/retention mapping; snapshot with checksums and tombstones; migrate derived state by explicit ownership; shadow reads with provenance parity, then reviewed single-writer cutover. Rollback: Return reads to native profile only if current grants, revisions and tombstones are synchronized; reconcile writes and preserve deletion; no resurrection of erased data.
- **Model Engine:** Start with a synthetic dataset and new jobs; import external metadata and immutable digests only after rights checks; export artifacts and version config; no migration of Company task state. Rollback: Pin prior approved serving digest; cancel/drain jobs, keep lineage/checkpoints and costs, quarantine artifacts; never claim an already performed training job was undone.

## Eventual repository transfer (not authorized)

If owner separately approves Company transfer, inventory active PRs/branches, tags, issues/releases, packages, GitHub App access, workflows, webhooks, Pages, settings and deployment references; resolve the occupied company namespace without losing content; preserve Git objects and provenance; compare pre/post refs and history; update URLs/remotes and validate CI independently. Do not migrate or replace the canonical repo now. No release or production actions in this documentation track.
