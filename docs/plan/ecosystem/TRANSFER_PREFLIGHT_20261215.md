# Organization transfer preflight

Recorded in Asia/Tehran on 2026-12-15. **Initial state: Blocked before repository mutations.** The source application is still the canonical repository. At initial inspection the destination held the documentation bootstrap. The available GitHub connector reports repository administration access but exposes neither repository rename nor transfer. The browser session showed the signed-out Settings response. An authenticated organization owner must use GitHub Settings or an appropriately authorized GitHub CLI session.

## Bootstrap rename receipt

Verified on 2026-12-15 at 12:05 Asia/Tehran. The owner-side rename now resolves numeric repository ID `1496696732` at [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap). Both bootstrap branch SHAs match the preflight bundle. The old organization path `EA-Agentic/company` returns HTTP 301 to the preserved bootstrap. The source repository still resolves as `ehsanasadi72/agentic-company` with ID `1476040642`. All 49 original source heads remain unchanged. The only additional source branch in the observed comparison was PR #213's preflight topic. The transfer request and after-transfer comparison remain blocked.

The installed connector returned HTTP 403 for production branch-protection records on both `main` and `develop`. It read the CI workflow and ruleset collection. The browser tab remained on GitHub sign-in. Privileged settings therefore remain unverified. Resume with an authenticated owner session for the settings export and native transfer. Complete post-transfer reconciliation before changing public canonical links or the default Pages and registry addresses.

## Ownership transfer receipt

Verified on 2026-12-15 Asia/Tehran. The source repository now resolves as [EA-Agentic/agentic-company](https://github.com/EA-Agentic/agentic-company) with ID `1476040642`. The personal address returns HTTP 301 to the transferred repository. The intended final name `EA-Agentic/company` still redirects to the documentation bootstrap, whose ID and original Git heads are preserved. Rename the transferred application repository from `agentic-company` to `company` in its repository Settings to finish the canonical address change.

All 49 initial source heads match the backup, including the original main and develop commits. Public GitHub API comparison found the same 13 Issues and every original PR with matching IDs and states. PR #213 is the additional PR at the observed checkpoint (200 total). There were zero tags and releases at both observations. All four public Actions workflow IDs and states match. The Documentation workflow and all six CI jobs on `31c403832ccd1952a2b9e97cf37591d99462a3d5` show success through the transferred repository. Privileged settings comparison remains unverified. These observations establish transfer and public data continuity under the intermediate name. Active canonical link changes remain pending the final rename and identity verification.

## Observed inventory and verification

| Item | Original application | Documentation bootstrap |
| --- | --- | --- |
| Repository ID | 1476040642 | 1496696732 |
| Current address | [ehsanasadi72/agentic-company](https://github.com/ehsanasadi72/agentic-company) | [EA-Agentic/company](https://github.com/EA-Agentic/company) |
| Default and release branch | `main` at `ac719914a37e647af734660aeca2ff419c0f407a` | `main` at `7c6f99987c00528ee22af8a1bc0e756b22e8f9e1` |
| Integration branch | `develop` at `bfcc404f3d2c275937e115cb541b7ad50d3608ec` | Documentation only |
| Refs | 49 branches, zero tags, 207 advertised PR refs | Two branches and one advertised PR ref |
| Public records | 13 Issues (2 open), 199 PRs (8 open), zero releases | Bootstrap documentation PR #1 merged |
| Git restoration | Full bare bundle verified; independently restored and compared all refs | Full bare bundle verified; independently restored and compared all refs |

The [machine-readable inventory](TRANSFER_PREFLIGHT_20261215.json) includes exact branch heads, Issue and PR IDs and states, workflow IDs, repository IDs, validation results and bundle SHA-256 values. The bundles and restore copies are stored in the operator's private local workspace outside the repository. The current source heads matched the backup at verification. A fresh comparison is required at cutover. The after-transfer inventory has not been generated.

Public GitHub REST reported zero visible repository rulesets, effective rules and environments. This does not establish that branch protection, organization policy or private integrations are absent. Anonymous access to protection, Actions policies, default workflow token permissions, webhooks, collaborators and container-package inventories was refused. Pages API returned 404 in the anonymous check. Export these settings in the owner session before changing either repository. Include organization creation permission, team and collaborator access, inherited rulesets, required checks and reviewers, protected environments, security features, Pages domains and package access. Record webhook and integration identifiers and configuration fingerprints without recording secrets. GitHub App installation scope was all repositories for both the personal account and the organization.

## Cutover and verification

1. Recheck source ID `1476040642`, bootstrap ID `1496696732` and the availability of `EA-Agentic/company-bootstrap`. Obtain the privileged settings inventory and confirm organization ownership/creation permission. Refresh bundle and inventory if any source references or records changed. Keep existing PR branches and the default branch.
2. Rename the existing documentation repository to `EA-Agentic/company-bootstrap`. Verify its numeric ID and original main SHA under the new name. Start the native GitHub ownership transfer of `ehsanasadi72/agentic-company` to organization `EA-Agentic` with repository name `company`. Never initialize the newly freed name using a source push.
3. Verify that `EA-Agentic/company` has the original source ID, that the old URL redirects, and that all branch/tag SHAs, Issues, PRs and releases match the cutover inventory. Check Git transport, contents/tree digest, both Apps, repository permissions and protections. Review any GitHub-generated diffs in issue assignment or integration settings. List each discrepancy and reconcile it with the owner before changing authority. Keep the bootstrap repository and the old-name redirect.
4. Only after identity verification, update active references on a focused Company PR to `develop` and use focused PRs for the companion default branches. Keep immutable SHA links, historical receipts, original evidence and ledger counts. Reconcile the bootstrap introduction against the transferred README rather than replacing it. Run the docs and permission checks again against the new address. Never promote the application branch, publish images or deploy as part of this migration.
5. If the bootstrap rename succeeds and the native transfer is rejected, verify source ownership, target availability and the absence of a pending transfer before treating a bootstrap rename-back as an available recovery step. If ownership has moved, preserve IDs and data while resolving integrations. Avoid moving the repository again on a partial verification failure.

See [GitHub transfer documentation](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository). GitHub may remove issue assignments for people outside the destination organization and applies destination organization permissions. Recently active or Marketplace-linked repository names may be retired. Verify package linkage and Pages separately from repository redirects.

## Compatibility and QA

- Original workflow source contains CI, Documentation and manually dispatched release-image publication. GitHub additionally lists Checkpoint evidence. The image workflow derives the GHCR path from `github.repository`, so a later publication would target `ghcr.io/ea-agentic/company-{api,web}`. Inventory existing package identity, access and consumers before any re-link. Keep deployment image pins and existing registry references until independently verified. Do not copy, rename or publish images during transfer.
- MkDocs defaults to the old Pages address, with an environment override. GitHub does not redirect Pages sites as it redirects a repository. Verify the destination Pages/deployment settings and update the default and canonical URLs only after the new address is established. No Pages deployment was triggered.
- Scoped static QA verified 7 published README files against the matching templates with their provenance footers, 14 byte-matching and parseable SVGs, all locally parsed README anchors and 42 unique external links (Git path lookup or HTTP 200). The public organization profile rendered in GitHub dark appearance at 1280 pixels on desktop and a 390 by 844 pixel mobile viewport. Both images loaded, the README article had no horizontal overflow at either width, and Architecture and Roadmap anchors were present. Logged-out GitHub offered a contrast preference but no light-theme selector in this browser session. Light appearance and individual repository mobile rendering remain unverified. Strict MkDocs built successfully from the inspected develop revision. Repository source inspection found no submodule entries, `CODEOWNERS` or Dependabot configuration in that revision.
- Public descriptions and topics were empty on all seven destination repositories at inspection. All seven report public visibility and `main` as default. These settings are inventoried for admin review.
- Checked source lifecycle through [the unified roadmap](../PROGRAM_ROADMAP.md), [Master Program](../master/README.md), [Native Memory](../memory/README.md), [Product Design](../../design/next/README.md) and [ecosystem ADRs](ARCHITECTURE_DECISIONS.md). The ledger contains 58 accepted of 171 and 156 started or accepted. Source starts are 154 of 154 source-bearing cards. Plan and threshold validators passed. No feature or acceptance state was changed.

## Phase progress at this checkpoint

Percentages are completed checks over the short checklist shown here. They measure migration work only. A partial or inaccessible check is not counted as complete.

| Phase | Progress | Checked and remaining |
| --- | ---: | --- |
| 1. Audit | 2/3 (67%) | Source plans and public Git inventory verified. Privileged settings remain blocked. |
| 2. Transfer | 4/6 (67%) | Identities, backup restoration, bootstrap rename and ownership transfer verified. The final repository rename and privileged comparison remain open. |
| 3. Organization | 2/3 (67%) | Seven public namespaces and documentation presence verified. Company source placement and final settings remain blocked. |
| 4. Synchronization | 1/3 (33%) | Dependency and active-link inventory recorded. Company and companion synchronization await cutover. |
| 5. Access | 1/3 (33%) | Connector access for both installations verified. Privileged administration and post-transfer access remain blocked. |
| 6. Branding QA | 3/5 (60%) | Static provenance/XML, links/MkDocs and dark responsive profile verified. Light rendering and individual repository mobile views remain open. |
| 7. Architecture | 2/2 (100%) | Product boundaries and evidence-based sequence reviewed and recorded. |
| 8. Git hygiene | 1/2 (50%) | Open work preserved and focused evidence branch prepared. Merge and verified branch cleanup remain pending. |
| 9. Validation | 2/4 (50%) | Baseline Git integrity and documentation checks passed. Post-transfer comparison and affected integration checks await transfer. |
| 10. Reporting | 1/2 (50%) | Preflight and resume steps recorded. Final before/after report awaits verification. |

## Implementation sequence

Keep Company writable for its own business state, including work authority, approvals and budget accounting. Workrooms compose capabilities within the existing Workspace; the Builder has no separate execution or authorization boundary. After P00 readiness, stabilize optional Company seams. Qualify Security Fabric and Gateway using a native profile plus an independent consumer before extracting services. Security Fabric owns policy and decision evidence while each consumer enforces current native permission. Gateway owns transport routing, observed usage and its own quotas. Evaluate Context Engine after the native Memory evidence and migration requirements are met. Qualify Model Engine on its own reproducible model lifecycle using existing engines. Platform coordinates compatibility and distribution. See [separation roadmap](SEPARATION_ROADMAP.md) and [integration contracts](INTEGRATION_CONTRACTS.md).
