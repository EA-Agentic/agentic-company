# FUND roadmap

Planning snapshot: 2026-12-15. `Complete` confirms the specific internal deliverable and its linked evidence. `Pending` is open work. `Blocked` requires a concrete external result or owner action. Percentages are complete tasks divided by three per phase, rounded to whole percentages. Total program deliverables: 16 of 24 complete (66.7%); no applicant, award or allocation has been verified. Funding milestones, Company acceptance and provider decisions have separate records.

P0 is immediate or an authorization gate. P1 is independent follow-up. Task dependencies are explicit. The coordinator maintains the records in Git; the actual applicant or upstream contributor owns the associated verification. New external action requires owner approval.

| Phase | Objective | Tasks complete | Progress |
| --- | --- | ---: | ---: |
| FUND-01 | Research and prioritize opportunities | 3/3 | 100% |
| FUND-02 | Verify eligibility and allowed use | 2/3 | 67% |
| FUND-03 | Improve public repository and brand credibility | 2/3 | 67% |
| FUND-04 | Contribute meaningful upstream work | 2/3 | 67% |
| FUND-05 | Collect verifiable project and contributor evidence | 2/3 | 67% |
| FUND-06 | Prepare program-specific application packages | 2/3 | 67% |
| FUND-07 | Track applications, renewals and follow-ups | 1/3 | 33% |
| FUND-08 | Govern credit allocation, use and expiry | 2/3 | 67% |

## FUND-01 — Research and prioritize opportunities

- **FUND-01-01 · P0 · complete — Inventory official AI and maintainer routes.** Dependencies: None. Acceptance: OpenAI, Anthropic, Kimi, Qwen, Qoder, DeepSeek and OpenRouter have dated, sourced rows. [Record](OPPORTUNITIES.md#ai-development-and-inference).
  Next: Recheck active terms monthly.
- **FUND-01-02 · P0 · complete — Inventory cloud, foundation, sponsorship and GPU routes.** Dependencies: None. Acceptance: Google, Microsoft, AWS, NVIDIA, GitHub, Hugging Face, Cloudflare and relevant OSS foundations have sourced status, including negative findings. [Record](OPPORTUNITIES.md#cloud-gpu-and-open-source-support).
  Next: Recheck offer terms and deadlines.
- **FUND-01-03 · P0 · complete — Rank the first screening queue.** Dependencies: `FUND-01-01`, `FUND-01-02`. Acceptance: Ranking reflects entry hurdles, workload fit and usable benefit. Unverified channels are excluded from forecasts. [Record](OPPORTUNITIES.md#ranked-shortlist).
  Next: Rerank with actual applicant and workload.

## FUND-02 — Verify eligibility and allowed use

- **FUND-02-01 · P0 · complete — Document entry, geography, product and usage rules.** Dependencies: `FUND-01-01`, `FUND-01-02`. Acceptance: Official prerequisites and separate product/jurisdiction rules are linked; ambiguities are labeled. [Record](ELIGIBILITY.md#provider-location-and-spending-constraints).
  Next: Refresh rules shortly before any approval.
- **FUND-02-02 · P0 · complete — Create a privacy-preserving screening process.** Dependencies: `FUND-02-01`. Acceptance: Checklist covers applicant, beneficiary, account, evidence, billing and award scope without collecting personal data in Git. [Record](ELIGIBILITY.md#decision-checklist).
  Next: Use the checklist on one shortlisted route.
- **FUND-02-03 · P0 · blocked — Verify real applicant and workload per shortlisted route.** Dependencies: `FUND-02-02`. Acceptance: The actual applicant privately corroborates all required route fields and records a redacted verdict. [Record](ELIGIBILITY.md#decision-checklist).
  Blocker: Applicant, destination, account facts and workload are unverified.
  Next: Owner screens Qoder and OpenAI first, then Kimi if community commitment fits; verify OpenRouter referral before treating it as actionable.

## FUND-03 — Improve public repository and brand credibility

- **FUND-03-01 · P0 · complete — Audit source provenance and public credibility.** Dependencies: None. Acceptance: Record public repository, source SHA, license, truthful alpha status and existing evidence. [Record](EVIDENCE.md#verified-public-baseline).
  Next: Refresh the public evidence at the application candidate.
- **FUND-03-02 · P0 · complete — Connect FUND while preserving branding scope.** Dependencies: `FUND-03-01`. Acceptance: Preserve exact BRAND priority and pause decisions, development and acceptance metrics, and link FUND to the unified plan. [Record](README.md#program-boundaries).
  Next: Use BRAND-01–04 and BRAND-08 outputs as they become verified.
- **FUND-03-03 · P1 · pending — Assemble the current shareable brand baseline.** Dependencies: `FUND-03-01`, `FUND-03-02`. Acceptance: Use current public docs, support policy, license and existing genuine project assets; verify source and content before attaching. [Record](EVIDENCE.md#verified-public-baseline).
  Blocker: Remaining BRAND output or a revision-specific asset review may be needed for individual forms.
  Next: Brand owner reviews each required asset and approves factual substitutions.

## FUND-04 — Contribute meaningful upstream work

- **FUND-04-01 · P0 · complete — Review ContextForge contribution rules and select candidates.** Dependencies: None. Acceptance: Link the pinned guide and current open issues; distinguish unassigned, triage and reserved work. [Record](OSS_CONTRIBUTIONS.md#upstream-shortlist).
  Next: Check issue activity and linked PRs immediately before selection.
- **FUND-04-02 · P0 · complete — Define focused deliverables and upstream evidence gates.** Dependencies: `FUND-04-01`. Acceptance: Capture scope, synthetic tests, upstream review and DCO expectations without taking work from any contributor. [Record](OSS_CONTRIBUTIONS.md#contribution-sequence).
  Next: Recheck #6034 and #7703; confirm scope with maintainers through an owner-authorized contribution action. Do not duplicate reserved issues.
- **FUND-04-03 · P1 · blocked — Complete one reviewable upstream contribution.** Dependencies: `FUND-04-02`. Acceptance: Fresh assignment check, actual scoped patch, tests, authorized submission, upstream review and genuine merged receipt. [Record](OSS_CONTRIBUTIONS.md#contribution-sequence).
  Blocker: Upstream scope/availability, authorized external action and merge are pending.
  Next: Recheck #6034 or #7703, including comments and overlapping PRs, and obtain contributor and scope approval.

## FUND-05 — Collect verifiable project and contributor evidence

- **FUND-05-01 · P0 · complete — Record current public implementation evidence.** Dependencies: `FUND-03-01`. Acceptance: An exact source SHA and public PR evidence support the stated implementation scope without invented metrics. [Record](EVIDENCE.md#verified-public-baseline).
  Next: Capture fresh evidence at the next owner-approved package review.
- **FUND-05-02 · P0 · complete — Define evidence receipt and disclosure rules.** Dependencies: `FUND-05-01`. Acceptance: Separate public evidence from personal/account records and document counting windows and proof requirements. [Record](EVIDENCE.md#verified-public-baseline).
  Next: Apply the schema to new contribution and test receipts.
- **FUND-05-03 · P1 · pending — Capture live requirement-specific proof.** Dependencies: `FUND-05-02`. Acceptance: Actual maintainer relationship, adoption, activity or use estimates meet relevant program definitions; every claim is attributable. [Record](ELIGIBILITY.md#decision-checklist).
  Blocker: Provider-specific metrics, private applicant role and workload measurements are not yet verified.
  Next: Collect only the genuine evidence needed by the first chosen track.

## FUND-06 — Prepare program-specific application packages

- **FUND-06-01 · P0 · complete — Draft program-specific briefs and identify blockers.** Dependencies: `FUND-01-03`, `FUND-02-02`, `FUND-05-01`. Acceptance: Eight briefs capture intended workloads and distinct route prerequisites, with no confidential identities or external submissions. [Record](APPLICATIONS.md#prepared-briefs).
  Next: Amend the first brief using the owner's verified route and current rules.
- **FUND-06-02 · P0 · complete — Define approval, budget and package checklist.** Dependencies: `FUND-06-01`. Acceptance: Proposed claims, usage forecast, exact revision and separate owner authorization are required. [Record](APPLICATIONS.md#package-checklist).
  Next: Apply the checklist to the first real package when proof exists.
- **FUND-06-03 · P0 · blocked — Prepare first owner-reviewable actual submission.** Dependencies: `FUND-02-03`, `FUND-05-03`, `FUND-06-02`. Acceptance: Verified route and private facts, current terms and cost estimate, matched answers and owner decision tied to exact revision. [Record](APPLICATIONS.md#package-checklist).
  Blocker: No applicant is verified and no application package is owner-approved.
  Next: Fill a private draft once prerequisites are evidenced.

## FUND-07 — Track applications, renewals and follow-ups

- **FUND-07-01 · P0 · complete — Create register schema, public initial state and follow-up policy.** Dependencies: `FUND-06-01`. Acceptance: Initial zero submissions and awards recorded, with explicit lifecycle and date for public-criteria refresh. [Record](APPLICATIONS.md#application-register).
  Next: Refresh current shortlist by 2027-01-14 or earlier for a decision.
- **FUND-07-02 · P0 · blocked — Record a genuinely approved application.** Dependencies: `FUND-06-03`, `FUND-07-01`. Acceptance: Owner-authorized application has a verified submission reference, date and next follow-up in the private register. [Record](APPLICATIONS.md#application-register).
  Blocker: No owner-approved application or external submission authorized.
  Next: Wait for route-specific owner authorization and receipt.
- **FUND-07-03 · P1 · blocked — Record a response, follow-up, renewal or explicit closure.** Dependencies: `FUND-07-02`. Acceptance: Real response and date or follow-up/renewal/closure decision recorded with a private receipt. [Record](APPLICATIONS.md#application-register).
  Blocker: No application has been submitted.
  Next: Follow the actual provider schedule after submission.

## FUND-08 — Govern credit allocation, use and expiry

- **FUND-08-01 · P0 · complete — Define credit, spend and expiration controls.** Dependencies: `FUND-02-02`. Acceptance: Policy covers account scope, credit and meter units, allowed usage, overage, invoice reconciliation, expiry and renewal. [Record](EVIDENCE.md#allocation-expiration-and-usage-policy).
  Next: Confirm controls are supported for an actual proposed award.
- **FUND-08-02 · P0 · complete — Check the accounting and rollover rules with a synthetic example.** Dependencies: `FUND-08-01`. Acceptance: Consumption, reservations, release and expiry reconcile in a synthetic example with zero real activation. [Record](EVIDENCE.md#synthetic-accounting-example).
  Next: Adapt the check to the grant's actual units and expiry rules.
- **FUND-08-03 · P0 · blocked — Enroll the first approved grant or credit award.** Dependencies: `FUND-07-03`, `FUND-08-02`. Acceptance: Private issued evidence and owner-authorized allowed consumption, quotas, expiry and cutoff recorded and checked. [Record](EVIDENCE.md#allocation-expiration-and-usage-policy).
  Blocker: No issued or approved award.
  Next: Appoint custodian and verify overage controls before any activation.

The [machine-readable ledger](funding-progress.json) records the current task decisions and public application and benefit totals. Link later genuine external evidence when it exists.
