# Canonical publication templates

Copy exact reviewed README and assets into destination after merging canonical documentation; record canonical revision and exact destination commits in [Integration Record](../INTEGRATION_RECORD.md). The canonical Company repository has its own application README. The Company template is an archival introduction to the original namespace bootstrap and points to the transferred application. Company active README is at the repository root; public main is eligible for a separately reviewed README-only mirror. All companion diagrams describe target architecture.

| Template | Destination |
|---|---|
| [platform](platform/README.md) | EA-Agentic/platform/README.md and assets/ |
| [company](company/README.md) | Historical template held in [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap) |
| [security-fabric](security-fabric/README.md) | EA-Agentic/security-fabric/README.md and assets/ |
| [gateway](gateway/README.md) | EA-Agentic/gateway/README.md and assets/ |
| [context-engine](context-engine/README.md) | EA-Agentic/context-engine/README.md and assets/ |
| [model-engine](model-engine/README.md) | EA-Agentic/model-engine/README.md and assets/ |
| [organization](organization/README.md) | [.github/profile/README.md](https://github.com/EA-Agentic/.github/blob/main/profile/README.md) and profile/assets (published; see Integration Record) |

Use original canonical source, preserve existing unique content, no unverified claims. Codex validates rendering, links, XML and docs build.

The 2026-12-15 provider-neutral presentation packet updates source templates and family assets for all seven destinations. After canonical integration, record the exact revision in a provenance footer on each published destination; keep existing historical refs. Concept licenses remain unset by explicit owner decision. Main publication must not transfer develop application code or trigger release/deployment.

See the [BRAND-08 public publication audit and handoff](../branding/BRAND_08_PUBLICATION_20261216.md) for the approved metadata, exact existing public source hashes, publication and independent verification gates.

## README v4 · 16 December 2026

Use the templates above and the root Company README for review. The previous [v3 packet](../branding/README_V3_20261216.md) is historical. Its publication instructions and `company-public-v3.json` are superseded.

After canonical review and merge, publish each template with its own cover (`assets/cover.png` for the organization, `assets/cover.jpg` for the other six templates), `assets/map.svg` and `assets/plan.svg`. The archive only needs the cover and timeline. Preserve existing legacy assets and provenance. Use `company-public-v4.json` for the separate Company main documentation PR. Check the baseline and existing paths before applying. Never copy develop runtime changes to main for this purpose.

The owner requested fresh art direction and copy across all eight surfaces. Company uses the [open C with three agents and a coordinating hub](../../../assets/agentic-company.svg) from concept 02. The organization retains the cloud and infinity mark. Both covers are 3000 × 960 PNG files. Keep the original WebP for reference. The other six covers pair the [supplied cloud and infinity mark](../../../assets/ea-agentic-mark.webp) with blue and turquoise product illustrations based on the same broad curves and circuit terminals. Keep the original blue and turquoise mark on white. The adjacent diagrams of agent coordination, routing, retrieval and other product themes are illustrative. The diagrams encode design relationships, not live service connections. The workshop screenshot is an existing sample. The plan dates identify the snapshot, not delivery commitments.

### Visual identity

Retain the existing covers and architecture maps. For roadmaps, use each project's existing vector from the [identity kit](../branding/assets/circuit-kit/README.md). Each diagram embeds a small copy so it renders independently. Use one shared palette across all products. Distinguish product roles through silhouettes. Use solid curved bands, short inset traces and round terminals for diagrams. Avoid particle effects and wireframes. The [architecture atlas](../branding/ATLAS.md) and [feature gallery](../branding/FEATURE_ILLUSTRATIONS.md) use the same style. Preserve text alternatives and distinguish proposed integrations from the active alpha.

### Codex verification

Check the docs build and existing workflows, internal links, portable paths and the rendered GitHub READMEs at narrow and desktop widths in both themes. Confirm that the public branch keeps its own quickstart, that the profile assets resolve from profile/assets, and that no proposal appears installable. Record exact published revisions in the integration record only after destination review and merge. No runtime, license, milestone or acceptance changes.
