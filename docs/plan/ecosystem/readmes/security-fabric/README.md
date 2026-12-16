<img src="assets/cover.jpg" alt="Security Fabric · proposal" width="100%" />

# Check access at the moment of use

Let applications consult a shared policy while keeping each permission check close to the action it protects.

**Security Fabric · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

## Access changed after approval

A teammate approves a report. Before an agent exports it, the teammate loses access to the workspace. The application should check the live permission again at export time.

A policy decision can narrow access. It cannot restore a revoked native grant. If a required policy service is unavailable, the application must refuse the operation.

## Architecture

<img src="assets/map.svg" alt="Access check · In application · Identity · Who is calling? · Native grant · Allowed here? · Policy decision · Which revision? · Audit record · What happened?" width="100%" />

- **Identity and policy:** scoped identity, access reviews, RBAC/ABAC/ReBAC, JIT and revocation.
- **Enforcement:** versioned policy, decision adapters and native enforcement points.
- **Security posture:** authorized evaluation, redaction, supply-chain scanning and auditable findings.

## What would prove it works?

Try the same revocation in two consumers. Record the policy revision and the decision each one enforced. Roll back the policy and verify that access stays revoked.

## Roadmap

<img src="assets/plan.svg" alt="01 — Map native permissions, 02 — Test two policy consumers, 03 — Verify revocation and outages" width="100%" />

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
