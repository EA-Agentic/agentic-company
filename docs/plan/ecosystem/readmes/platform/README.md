<img src="assets/cover.jpg" alt="EA Agentic Platform · system design" width="100%" />

# How the projects fit together

What would it take to replace a model router without changing who can approve a task?

This repository documents how EA Agentic projects could work together. Start with the [architecture](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/ARCHITECTURE.md), [ownership rules](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md) or [versioned interfaces](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md). To run software locally, use [Agentic Company](https://github.com/EA-Agentic/company/tree/develop).

[Example request](#architecture) · [Services](#proposed-services) · [Roadmap](#roadmap)

## Architecture

Consider a request that times out after it leaves the application. Here is how the proposed contract divides responsibility.

1. **Company** checks permission and records what the caller asked to do.
2. **The service** handles the request within that scope and returns a receipt identifying the operation and its outcome.
3. **The caller** keeps an ambiguous outcome open for reconciliation. A timeout alone cannot justify repeating an action.

<img src="assets/map.svg" alt="Company can request policy decisions, cited text, model or tool responses and model history from four independent proposed services." width="100%" />

Each service would own its data. A consumer would use a versioned interface instead of writing to another product’s database.

### What should a receipt tell you?

A reviewer should be able to match the request to its caller, operation, interface version and observed outcome. When a service cannot confirm completion, the caller needs a way to check the destination without replaying the request.

## Proposed services

- [**AI Gateway**](https://github.com/EA-Agentic/gateway) — Which endpoint handled a request, and what came back?
- [**Security Fabric**](https://github.com/EA-Agentic/security-fabric) — Was the caller still allowed to act when the tool ran?
- [**Context Engine**](https://github.com/EA-Agentic/context-engine) — Which source informed the answer, and can the reader still access it?
- [**Model Engine**](https://github.com/EA-Agentic/model-engine) — Which dataset and evaluation produced the model in service?

## When can a service stand alone?

A second client must be able to use it independently. Reviewers should be able to reproduce failures, upgrade one side and restore a compatible version without losing evidence.

## Roadmap

<img src="assets/plan.svg" alt="ECO-00 — Assign ownership — Name the writer for each record. ECO-01 — Test the local path — Run Company on its own. ECO-02 — Verify shared interfaces — Compare receipts from two clients. ECO-03 — Move context safely — Recheck access after import. ECO-04 — Reproduce a release — Match the model to its evaluation. ECO-05 — Upgrade one service — Restore a compatible version." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

## Contributing

Propose a compatibility test with an expected result and a rollback path.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/platform/README.md)
