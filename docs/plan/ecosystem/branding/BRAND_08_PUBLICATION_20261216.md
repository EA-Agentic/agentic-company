# BRAND-08 — public GitHub publication and navigation

Date: 2026-12-16. Baseline: [c8ad91be565c](https://github.com/EA-Agentic/company/commit/c8ad91be565c346e624a155f367652337c64cbb2). Owner explicitly approved publication of the BRAND-02 wording and BRAND-03 visual identity and public presentation settings on this date; approval does not grant a new license, change visibility, authorize an external submission or attest to runtime capabilities. Historical acceptance and development ledgers are unchanged.

## Verified existing public surfaces

All eight public default-branch README files were inspected at exact commits. Seven companion README bodies plus provenance footer match canonical source exactly; 14 companion asset blobs match their canonical sources. All 40 distinct relative file references resolve at their pinned destination commits, and 23 explicit navigation anchors correspond to headings. The public organization page rendered the portfolio header, product links, maturity labels and contribution path in the browser accessibility tree. This is not a full viewport/theme visual QA receipt.

| Destination at audited commit | README blob prefix | Relative files | Navigation anchors | Observed metadata |
|---|---|---:|---:|---|
| [EA-Agentic/company](https://github.com/EA-Agentic/company/blob/1223f9945447f400d7468dd747f2eecc5796ac9a/README.md) | `886d402c06e2` | 26 | 5 | Existing description; topics empty |
| [EA-Agentic/platform](https://github.com/EA-Agentic/platform/blob/8141be84dd1718e421d9061ad38f62d9a1c48d6a/README.md) | `47606c4e5738` | 2 | 3 | Description empty; topics empty |
| [EA-Agentic/gateway](https://github.com/EA-Agentic/gateway/blob/2fc063877ea4fe79883a31437199d2f8d38c54f3/README.md) | `5b956d4e4440` | 2 | 3 | Description empty; topics empty |
| [EA-Agentic/security-fabric](https://github.com/EA-Agentic/security-fabric/blob/afd29437e63ca18881bb3962a62fc3f03683692f/README.md) | `98e8b1891730` | 2 | 3 | Description empty; topics empty |
| [EA-Agentic/context-engine](https://github.com/EA-Agentic/context-engine/blob/8eecc7da7d07c3284c8b77159db837263605a774/README.md) | `050ef0b5cbaa` | 2 | 3 | Description empty; topics empty |
| [EA-Agentic/model-engine](https://github.com/EA-Agentic/model-engine/blob/ae5d4191a69531f886e85099766270e5054d9488/README.md) | `6fc171a9deb9` | 2 | 3 | Description empty; topics empty |
| [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap/blob/6ff11c90ee06a35711afb9e138bea215e89ff9a6/README.md) | `8efc4d64540a` | 2 | 0 | Description empty; topics empty |
| [EA-Agentic/.github](https://github.com/EA-Agentic/.github/blob/37c0f97229d2c9032255aa96fe329ffb1c0f6d28/profile/README.md) | `b6b21f15ef3e` | 2 | 3 | Description empty; topics empty |

Full immutable references, link paths and asset hashes: [machine-readable audit](BRAND_08_PUBLICATION_20261216.json). External third-party link uptime and all desktop/mobile/theme crops were **not** independently verified. Existing GitHub repos are public, not archived; only Company declares Apache-2.0. No new license is approved.

## Source changes

- Add role-specific Start here guidance to organization, platform and four concept templates. Direct navigation to native alpha evidence, actual boundaries, atlas and evaluation plans; keep concept maturity, contribution and security paths.
- Add the active Company readiness link and historical bootstrap's current atlas/readiness links. Preserve existing hero images and historical provenance. No code, capability, release or workflow changes.
- Keep Company public main more conservative than active develop. Its existing readiness badge, quickstart and architecture links already resolve. For a separately reviewed README-only main PR, add a direct Readiness link to its existing `docs/PUBLIC_READINESS.md` and an absolute canonical develop atlas link if that atlas is integrated; only use files available at main or verified absolute paths. Never publish develop code, or copy newer capabilities wholesale.
- Publication packet must be merged on develop before it is mirrored. Use the exact reviewed template body with a provenance footer pointing to the integrated SHA. Do not copy unchanged images again. Preserve destination history and unique files. Record source and destination SHA, PR, readme blob, hashes, checks and date in the integration record or a subsequent receipt. For Company main, record the independent diff and exact check result.

## Approved metadata — execution pending

| Repository | Description | Suggested topics |
|---|---|---|
| EA-Agentic/company | Self-hosted alpha workspace for scoped AI agent work, human review and evidence. | `agentic-ai`, `agentops`, `self-hosted` |
| EA-Agentic/platform | Coordination documentation for independent EA Agentic products and shared compatibility goals. | `architecture`, `agentic-ai` |
| EA-Agentic/gateway | Concept for versioned model, tool and protocol connectivity with observable routing. | `architecture`, `ai-gateway`, `mcp` |
| EA-Agentic/security-fabric | Concept for policy decisions, scoped access and security evidence across AI systems. | `architecture`, `ai-security`, `policy` |
| EA-Agentic/context-engine | Concept for scoped memory, retrieval and provenance across AI workflows. | `architecture`, `context-management` |
| EA-Agentic/model-engine | Concept for reproducible datasets, model evaluation and training/serving lifecycle. | `architecture`, `model-lifecycle` |
| EA-Agentic/company-bootstrap | Historical EA Agentic bootstrap; current development lives in EA-Agentic/company. | Leave unchanged |
| EA-Agentic/.github | GitHub organization for the Company alpha and proposed companion infrastructure. | Leave unchanged |

Descriptions for concepts explicitly describe intended scope. Topics are discovery labels, not conformance claims. Keep current homepage, visibility, archive state, branch protection, access, licensing and release settings unchanged. The owner approved the wording and visual kit in [Positioning](POSITIONING.md) and [Identity](IDENTITY.md); the existing hero files remain preserved. Use `assets/identity/organization-avatar.png` for the organization avatar and matching `*-social.png` for supported repository social previews. For the organization-profile repository, use the organization social export. Do not assume GitHub supports independent repository avatars. No trademark clearance or registration inferred.

The current connector supports Git operations but does not expose administrative metadata/preview mutations; the inspected browser was signed out. Owner approval is recorded; no claim of settings having been applied. Use owner-authenticated Codex/UI for that specific administrative work after canonical merge; no request to weaken security or bypass CI.

## Acceptance and handoff

| Gate | State at preparation |
|---|---|
| Baseline README and asset audit | Complete (8/8, 40/40 relative links, 23/23 nav anchors, 14/14 matching assets) |
| Role-specific revised navigation and publication recipe | Source complete; focused PR and checks required |
| Owner positioning/identity approval | Approved 2026-12-16 |
| Mirror revised exact sources and provenance to public destinations | Pending canonical merge, destination PR review and read-back |
| Apply metadata, organization avatar and repo previews | Pending authorized administration; preserve existing settings outside approved scope |
| Independent visual/link QA | Pending Codex: each real destination, desktop/mobile light/dark, image crops/alt, nav and links; record screenshots only if genuine, no secret or private data |

Codex: check exact integrated commit, verify Markdown links and XML, run required docs check, inspect focused diffs. Publish seven templates as above, verify main patch separately; apply approved public metadata and supported preview assets, and read back actual state. Capture exact source and destination commits, PR links, observed settings and rendering results. If CI or administration is blocked, record the specific blocker; do not imply completion based solely on a source file. Do not submit applications, contact providers, deploy, purchase, or change historical acceptance.

## Publication execution receipt — 2026-12-16

Canonical [PR #226](https://github.com/EA-Agentic/company/pull/226) merged after successful normal CI and Documentation, at `451bb4567b1882a1f7cbc7028f487287c6e0c92b`. Seven companion destination README-only PRs merged after GitHub reported clean; no registered PR workflows/status contexts, one-file diff and exact post-merge readback. The original hero/architecture assets remain unchanged. Exact per-destination receipt:

| Repository | PR | Merge SHA | Verified README blob |
| --- | --- | --- | --- |
| EA-Agentic/platform | [#4](https://github.com/EA-Agentic/platform/pull/4) | [`c45448841cd8`](https://github.com/EA-Agentic/platform/commit/c45448841cd8503dbe619fef3d532b9ab798c570) | `96add2c0c90ec570fc995d868d1af18aad7fdb79` |
| EA-Agentic/gateway | [#4](https://github.com/EA-Agentic/gateway/pull/4) | [`36f987974d65`](https://github.com/EA-Agentic/gateway/commit/36f987974d65e0a08f3a7b9b4f87134d48b6a28d) | `bb8810886d9874df6dfe9b872ce7406608a8d0dd` |
| EA-Agentic/security-fabric | [#4](https://github.com/EA-Agentic/security-fabric/pull/4) | [`3a02834f97fc`](https://github.com/EA-Agentic/security-fabric/commit/3a02834f97fca2f2a429f4f641019b3d0bff6fd2) | `4d1cf6d921e17eb64e9848812570e5f20c8f5373` |
| EA-Agentic/context-engine | [#4](https://github.com/EA-Agentic/context-engine/pull/4) | [`7ace3f605014`](https://github.com/EA-Agentic/context-engine/commit/7ace3f60501482bf485461d3dde38e5a56fa9c2b) | `f54e4ae53f8f74aea6fc95d07fb63d3774c3c8cd` |
| EA-Agentic/model-engine | [#4](https://github.com/EA-Agentic/model-engine/pull/4) | [`dee62c620ff9`](https://github.com/EA-Agentic/model-engine/commit/dee62c620ff9b5a308e03df9a69c5904bb49cae5) | `0b33fb58273d0f4e0086212531959676979e2f22` |
| EA-Agentic/company-bootstrap | [#4](https://github.com/EA-Agentic/company-bootstrap/pull/4) | [`da40fe072297`](https://github.com/EA-Agentic/company-bootstrap/commit/da40fe072297a3070a601e91f6eaf37bd9444eac) | `96cc79f23fe9c23f04d53c68e7fdb07b30f9bdf3` |
| EA-Agentic/.github | [#4](https://github.com/EA-Agentic/.github/pull/4) | [`0c809c0fe4db`](https://github.com/EA-Agentic/.github/commit/0c809c0fe4dbfba124744c611679451d0158098f) | `4e11edc1d18f7ff41946e25a6d012b2d40f2ad79` |

Company public main readiness-only mirror [PR #228](https://github.com/EA-Agentic/company/pull/228), candidate `50e3155b5152955fca76f0e927e8584cec89f226`, documentation successful; full CI pending at receipt. No new capability claims or develop code copied. [GitHub execution receipt](https://github.com/EA-Agentic/company/pull/226#issuecomment-7762091666). Public administration and independent actual viewport/theme/accessibility remain pending; apply the already approved metadata and matching visual exports through authorized settings, record observed state. No new licenses or scope changes.
