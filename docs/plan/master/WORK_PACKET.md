# Bounded implementation packet

Use this template before coding a new master work package or its child card. The master catalog is a high-level scope, not permission to change every file or a finished source audit. Existing canonical, MEM and DSN cards retain their authoritative definitions and gates. Record actual source and overlap; do not duplicate existing behavior to make a new card count.

```yaml
id: MPxx-yy-czz
parent: MPxx-yy
title: specific production outcome
baseline:
  develop_commit: exact SHA
  tree: exact tree SHA
existing_requirements:
  original_card_ids: []
  supplemental_card_ids: []
  existing_implementation_paths: []
  gap: exact missing behavior and supporting evidence
dependencies: []
ownership:
  assigned_agent: named workstream
  read_paths: []
  write_paths: []
  new_paths: []
  locks: []
contract:
  input: typed bounded input and source identity
  output: actual result/receipt and state transitions
  authority: actor, workspace, project, app, grants, current checks
  transaction: idempotency, concurrency, persistence, restart boundary
  failure_modes: []
  compatibility: existing API, migrations, data, old receipts
  non_goals: []
acceptance:
  source_criteria: []
  gates:
    - name: relevant exact gate
      checks: []
      evidence_class: unit_fixture / real_service / live_provider / human_review
  negative_cases: []
  browser_or_normal_route: exact workflow where applicable
result:
  state: planned
  source_commits: []
  pull_requests: []
  tested_commit: null
  tested_tree: null
  executed: 0
  passed: 0
  failed: 0
  skipped: 0
  blocked: 0
  not_run: []
  evidence_paths: []
  blockers: []
  limitations: []
```

Record an explicit decision when a requirement is already satisfied, partially satisfied or overlaps another package. Reuse the same source/evidence references only if the acceptance criterion and scope truly match; do not count it twice in a global denominator. Reserve shared migration, authorization, schema, API client, UI design, ledger and worker locks before parallel edits. Merge small coherent source packages into develop with exact verification. Re-read changes from other workstreams before each integration. If an external dependency is unavailable, record exact blocker and proceed with independent source work; no simulated substitute counts as live evidence.

Suggested statuses: planned, in_progress, source_integrated, accepted, blocked, deferred. For actual source completion, define all implementation-bearing child requirements after source audit; then report integrated-complete child cards over those requirements, not all started cards. For acceptance use the separately applicable checks/gates with exact evidence. A deferred/blocked required source item is not completed. Preserve source/acceptance counts and frozen scope changes in Git.
