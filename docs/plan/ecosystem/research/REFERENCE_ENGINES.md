# Reference engine evaluation

These are candidates from owner direction and existing governance/interop/native memory studies. Links indicate public references, not integrated components or endorsements. Evaluate exact versions, license rights, self-host options, security model, maintenance, performance on equivalent fixtures, contracts and rollback before adoption.

## Security Fabric

[OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails), [Guardrails AI](https://github.com/guardrails-ai/guardrails)

**Evaluation:** Reference threat model, PDP adapter and distributed enforcement contracts; policy admin, security posture, model/data/supply-chain checks, sandbox and protocol adapters. Exit: GOV-01–07 mapping; two independently governed consumers; actual invocation auth, negative/revocation/outage/rollback tests; versioned policy and audit; license/security review.

## AI Gateway

[LiteLLM](https://github.com/BerriAI/litellm), [ContextForge](https://github.com/IBM/mcp-context-forge), [agentgateway](https://agentgateway.dev/)

**Evaluation:** Evaluate reuse of LiteLLM, ContextForge and agentgateway; select supported transport adapters; normalize usage and unknown outcomes; implement only verified gaps. Exit: Independent client + Company integration; version-pinned provider and MCP read; A2A only after conformance; timeout/unknown/retry, quota and isolation receipts.

## Context Engine

[Native Memory program](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/memory/README.md) (Hindsight, Mem0, Zep/Graphiti, Letta, Cognee and GBrain research)

**Evaluation:** Complete native plan; define versioned retain/recall/context/forget API, prove independent consumer and portable storage/profile. Exit: Native Memory evidence; scoped hybrid retrieval and quality measures; independent consumer; access revocation, derived disclosure, export/import, erasure and recovery.

## Model Engine

[Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama), [KServe](https://kserve.github.io/website/)

**Evaluation:** Integrate existing local training, tracking, registry and serving tools; qualify rights/lineage, reproducibility, isolated GPU profiles, evaluation and promotion; no new model engine from scratch. Exit: Reproducible small local lifecycle; rights and digest verification; resource isolation, cancellation, registry/serving rollback; standalone consumer and evidence.

Avoid implementing a new IdP, universal policy language, inference engine, scheduler or gateway transport. Compare OPA control-plane distribution, Cerbos PDP, Cedar typed schema, OpenFGA relationships, Keycloak identity, AuthZEN decision semantics, Envoy ext_authz, ToolHive lifecycle and guardrails without conflating them. Test actual invocation, not discovery alone. Gateway: separate LLM routing, MCP mediation and A2A, accounting and independent service operation. Model lifecycle: select training, tracking, serving components only for qualified profiles. Context: preserve [Native Memory reference capabilities](../../memory/REFERENCE_CAPABILITIES.md); do not duplicate the plan.

No new provider installation or external evaluation is authorized.
