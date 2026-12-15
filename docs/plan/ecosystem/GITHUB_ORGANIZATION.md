# GitHub Organization and publication policy

> The original application now lives at [EA-Agentic/company](https://github.com/EA-Agentic/company) with ID `1476040642`. [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap) retains the documentation repository with ID `1496696732`.

GitHub MCP installation inventory 2026-12-14 confirmed `EA-Agentic` and `ehsanasadi72` with all repositories selected and reported pull/push access. Six Organization repositories were visible and size 0, default branch main. Existing canonical repository remains [ehsanasadi72/agentic-company](https://github.com/ehsanasadi72/agentic-company); no transfer, mirror, deletion, renaming or history rewrite.

| Repository | Bootstrap |
|---|---|
| [platform](https://github.com/EA-Agentic/platform) | Ecosystem overview and compatibility targets |
| [company](https://github.com/EA-Agentic/company) | Documentation-only pointer to original Company |
| [security-fabric](https://github.com/EA-Agentic/security-fabric) | Concept README |
| [gateway](https://github.com/EA-Agentic/gateway) | Concept README |
| [context-engine](https://github.com/EA-Agentic/context-engine) | Concept README |
| [model-engine](https://github.com/EA-Agentic/model-engine) | Concept README |
| [.github](https://github.com/EA-Agentic/.github) | Public organization profile and local SVGs; published |

## Git workflow

1. Review exact develop ref, docs, existing PRs and branch states. Use a short-lived docs branch from exact current develop. Merge a focused PR only after source review and repository rules.
2. Publish from merged canonical templates. For an empty destination, the first documentation-only commit necessarily establishes its default branch; later changes use focused PRs. If a destination is non-empty, inspect existing history and use a branch/PR without overwriting unique work.
3. Record each destination path, source canonical revision, commit/PR, review, merge and blockers back in [Integration Record](INTEGRATION_RECORD.md).
4. Do not promote main application source, fabricate tests, copy canonical source, delete branches with unique commits or force push. Connector does not expose create-repository or delete-ref actions; request owner/Codex for these specific operations.

Existing Apache-2.0 license remains Company policy. New products are documentation concepts; license review before source publication. No public release, star/download or security-performance claims.

## Verified publication update

The six existing public repositories now have README.md and two local SVGs on their main branches, with the six documentation-only PRs merged. See [exact integration receipts](INTEGRATION_RECORD.md). The Company namespace is not a source mirror. The owner has since created the public .github repository. Its profile and local assets are merged in PR #1; all seven destinations now have their planned documentation. The connector cannot create repositories or delete branch refs. No original repository transfer or main change occurred.

## Owner-authorized transfer preflight

See the [2026-12-15 preflight](TRANSFER_PREFLIGHT_20261215.md) for the current identity and privilege checks. The Company namespace still contains the original documentation bootstrap. Repository administration must be authenticated before the cutover.

The bootstrap rename is now verified at [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap) with its original repository ID and branch heads. The [rename receipt](TRANSFER_PREFLIGHT_20261215.md#bootstrap-rename-receipt) records the remaining native ownership transfer blocker.

Native ownership transfer of source repository ID `1476040642` to [EA-Agentic/agentic-company](https://github.com/EA-Agentic/agentic-company) is verified. See the [transfer receipt](TRANSFER_PREFLIGHT_20261215.md#ownership-transfer-receipt). The final repository name `company` is pending.

The final canonical namespace and six companion default branches have verified publication receipts. See [Integration Record](INTEGRATION_RECORD.md#canonical-readme-publication-receipts) for the administrator-only policy comparison boundary.
