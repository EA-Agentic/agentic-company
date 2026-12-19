<img src="assets/cover.jpg" alt="Security Fabric · proposal" width="100%" />

# Check access at the moment of use

Let applications consult a shared policy while keeping each permission check close to the action it protects.

**Security Fabric · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

[Architecture](#architecture) · [Verification example](#verification-example) · [Roadmap](#roadmap) · [Contributing](#contributing)

## Access changed after approval

A teammate approves a report. Before an agent exports it, the teammate loses access to the workspace. The application should check the live permission again at export time.

A policy decision can narrow access. It cannot restore a revoked native grant. If a required policy service is unavailable, the application must refuse the operation.

## Architecture

<img src="assets/map.svg" alt="The proposed service returns a policy verdict. The app also checks the current grant and enforces both checks before calling a tool." width="100%" />

### Where is access enforced?

- **Identify the caller.** Carry the human, service or agent identity and the requested action to the enforcement point.
- **Check the live grant.** Evaluate the current application permission and any required policy before invoking the tool.
- **Keep the decision.** Record the policy revision, decision and enforcement result without exposing credentials.

## Verification example

Try the same revocation in two consumers. Record the policy revision and the decision each one enforced. Roll back the policy and verify that access stays revoked.

**Evidence to keep** — Caller, requested action, policy version and whether the export was blocked.

[Read the governance design](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md) · [Proposed interface](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md)

## Roadmap

<img src="assets/plan.svg" alt="01 — Map native permissions — Identify who can approve a call. 02 — Compare two clients — Check the same policy decision. 03 — Revoke access mid-task — Test policy outages separately." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

<details>
<summary>Design notes and technologies under consideration</summary>

- [Native governance program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md)
- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

Candidates for comparison include [OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) and [Guardrails AI](https://github.com/guardrails-ai/guardrails). No integration or license choice is implied.

</details>

## Contributing

Propose a permission change that a second application should enforce the same way.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/security-fabric/README.md)
