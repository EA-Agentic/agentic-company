<img src="assets/cover.png" alt="EA Agentic · project index" width="100%" />

# Self-hosted AI for team projects

**EA Agentic** helps teams assign work to AI agents, inspect the output and decide what to accept.

**[Try Agentic Company](https://github.com/EA-Agentic/company/tree/develop)** · [Watch the sample](https://github.com/EA-Agentic/company/blob/develop/docs/assets/workshop-demo.mp4) · [Explore services](#explore-the-proposed-services) · [Roadmap](#roadmap)

## Start with Agentic Company

Imagine asking an agent to verify a preview before you publish release notes. The reviewer needs the endpoint, the response and the time of the check. A green task alone leaves all three unanswered.

[Agentic Company](https://github.com/EA-Agentic/company) keeps the assignment, the work and the review in one workspace. In the [local walkthrough](https://github.com/EA-Agentic/company/blob/develop/docs/WORKSPACE.md), you run the check yourself and record the result. The sample works without a model key.

**Available today** · Company is an Apache-2.0 alpha for a trusted local operator. [Check current limits](https://github.com/EA-Agentic/company/blob/develop/docs/PUBLIC_READINESS.md) before deploying.

## Explore the proposed services

These four projects are proposals. You can run Company without installing any of them.

- [**AI Gateway**](https://github.com/EA-Agentic/gateway) — Which endpoint handled a request, and what came back?
- [**Security Fabric**](https://github.com/EA-Agentic/security-fabric) — Was the caller still allowed to act when the tool ran?
- [**Context Engine**](https://github.com/EA-Agentic/context-engine) — Which source informed the answer, and can the reader still access it?
- [**Model Engine**](https://github.com/EA-Agentic/model-engine) — Which dataset and evaluation produced the model in service?

[Platform](https://github.com/EA-Agentic/platform) describes how the projects could connect while Company keeps control of tasks, permissions and review. [Company Bootstrap](https://github.com/EA-Agentic/company-bootstrap) preserves the transfer history.

## How the pieces fit together

<img src="assets/map.svg" alt="Company handles assignment, agent execution and human review. Optional proposals would return policy decisions, cited excerpts, model replies with receipts or model training history." width="100%" />

For example, an agent checking a preview could ask Security Fabric whether it may call a tool. Company would still check its own permissions before acting. The reviewer would use the recorded response to decide whether to accept the work.

[Architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md) · [Illustrated workflows](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/FEATURE_ILLUSTRATIONS.md) · [Ownership rules](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md)

## Roadmap

<img src="assets/plan.svg" alt="ECO-00 — Define project roles — Document who owns each action. ECO-01 — Verify Company alone — Run a task without extra services. ECO-02 — Route a permitted call — Check the decision and the reply. ECO-03 — Move saved context — Keep citations intact after import. ECO-04 — Trace a model release — Find the dataset behind a reply. ECO-05 — Package the services — Rehearse upgrades and rollback." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

## Contributing

Try the workshop and tell us where the next step was unclear.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/organization/README.md)
