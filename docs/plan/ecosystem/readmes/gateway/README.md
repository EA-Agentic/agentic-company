<img src="assets/cover.jpg" alt="AI Gateway · proposal" width="100%" />

# Trace a request across endpoints

Route model requests and tool calls through one interface while each application controls what its agents can do.

**AI Gateway · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

[Architecture](#architecture) · [Verification example](#verification-example) · [Roadmap](#roadmap) · [Contributing](#contributing)

## A request timed out. Did it run?

A support assistant requests a read from an approved MCP server. The connection drops after the request leaves the client. A useful trace would identify the route revision, the endpoint and whether any reply arrived.

If the gateway cannot confirm delivery, it should record the outcome as unknown. The caller can investigate before deciding whether a retry is safe.

## Architecture

<img src="assets/map.svg" alt="A proposed gateway routes a scoped call to a model or MCP tool. The app checks uncertain outcomes before retrying." width="100%" />

### Which requests can be routed?

- **Model calls.** Select an endpoint using a versioned route. Record usage and quota decisions with the selected revision.
- **Tool calls.** Discover tools through the Model Context Protocol (MCP) and limit each request to the scope the application grants.
- **Receipts.** Distinguish a confirmed reply, a refusal and a lost connection after dispatch. Only the application can decide whether to repeat the operation.

## Verification example

Pin a model endpoint and a scoped MCP read. Repeat both from Company and a second client. Compare receipts for success, timeout and quota refusal.

**Evidence to keep** — Route revision, request ID, dispatch time and last observed response.

[See the bounded read in Company](https://github.com/EA-Agentic/company/blob/develop/docs/MCP_READ_OPERATION.md) · [Proposed interface](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md)

## Roadmap

<img src="assets/plan.svg" alt="01 — Compare routers — Replay the same request on each. 02 — Check model and MCP calls — Trace a reply and a timeout. 03 — Evaluate A2A support — Test a handoff between agents." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

<details>
<summary>Design notes and technologies under consideration</summary>

- [Native bounded MCP read](https://github.com/EA-Agentic/company/blob/develop/docs/MCP_READ_OPERATION.md)
- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

Candidates for comparison include [LiteLLM](https://github.com/BerriAI/litellm), [IBM ContextForge](https://github.com/IBM/mcp-context-forge) and [agentgateway](https://agentgateway.dev/). No integration or license choice is implied.

</details>

## Contributing

Share a timeout trace with credentials removed and describe which outcome you could verify.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/gateway/README.md)
