<img src="assets/cover.jpg" alt="AI Gateway · proposal" width="100%" />

# Trace a request across endpoints

Route model requests and tool calls through one interface while each application controls what its agents can do.

**AI Gateway · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

## A request timed out. Did it run?

A support assistant requests a read from an approved MCP server. The connection drops after the request leaves the client. A useful trace would identify the route revision, the endpoint and whether any reply arrived.

If the gateway cannot confirm delivery, it should record the outcome as unknown. The caller can investigate before deciding whether a retry is safe.

## Architecture

<img src="assets/map.svg" alt="AI Gateway · Route revision · Application · Grants scope · Model endpoint · Inference · MCP endpoint · Scoped read · Receipt · Route + outcome" width="100%" />

- **Models:** versioned endpoints, streaming, route profiles, quotas and usage.
- **Tools and protocols:** scoped catalog, capability negotiation and target LLM/MCP/A2A adapters.
- **Evidence:** correlated transport receipts, timeout and unknown-outcome handling.

## What would prove it works?

Pin a model endpoint and a scoped MCP read. Repeat both from Company and a second client. Compare receipts for success, timeout and quota refusal.

## Roadmap

<img src="assets/plan.svg" alt="01 — Compare routing engines, 02 — Test a model and MCP read, 03 — Evaluate A2A support" width="100%" />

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
