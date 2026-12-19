<img src="assets/cover.jpg" alt="Context Engine · proposal" width="100%" />

# Trace an answer to its sources

Return relevant passages with their sources, revisions and access rules so a reviewer can trace an answer back to the material behind it.

**Context Engine · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

[Architecture](#architecture) · [Verification example](#verification-example) · [Roadmap](#roadmap) · [Contributing](#contributing)

## A runbook changed overnight

An agent retrieves an old deployment command. The reviewer needs to know which runbook revision supplied it and whether a newer revision superseded it.

The proposed service would check access before returning an excerpt and attach a source reference. Removing access must also affect cached and derived context.

## Architecture

<img src="assets/map.svg" alt="The proposed engine finds candidates, checks access and returns cited text. The application rechecks access before display." width="100%" />

### What makes an excerpt usable?

- **Find candidates.** Search within the requested workspace and keep a reference to each source revision.
- **Check visibility.** Recheck access and retention before returning text, including summaries derived from the source.
- **Assemble the answer.** Fit approved excerpts into the available context and return citations so the reader can inspect the originals.

## Verification example

Index two synthetic revisions, revoke one and query again. Export, restore and repeat the query. Erased content must stay absent throughout recovery.

**Evidence to keep** — Source revision, visibility decision and the passages returned after access changed.

[Explore the native memory plan](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md) · [Proposed interface](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md)

## Roadmap

<img src="assets/plan.svg" alt="01 — Check native memory — Trace an excerpt to its source. 02 — Export and retrieve — Preserve citations across imports. 03 — Test deletion and restore — Keep erased records out of search." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

<details>
<summary>Design notes and technologies under consideration</summary>

- [Native Memory program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md)
- [Product boundaries](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

Candidates for comparison include [Native Memory research (Hindsight, Mem0, Zep/Graphiti, Letta, Cognee, GBrain)](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md). No integration or license choice is implied.

</details>

## Contributing

Share a synthetic retrieval case with the passages you expect to be included and excluded.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/context-engine/README.md)
