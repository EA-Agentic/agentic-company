# Product boundaries and extraction acceptance

All companion capabilities below are planned. Existing Company capabilities are source-backed inventory summaries, not feature-completion declarations. No new schema or service is frozen by this document.

## Agentic Company

**Current status:** [EA-Agentic/company](https://github.com/EA-Agentic/company) contains the original alpha application. The original documentation bootstrap is preserved under [EA-Agentic/company-bootstrap](https://github.com/EA-Agentic/company-bootstrap).

### Target feature architecture
- Native Agent Runtime and Harness; SuperAgents; multi-agent orchestration
- Workrooms and Workroom Builder; capability composition; organizational management
- Workflow and automation; Computer Use and Workbench; AgentOps and Agent Evaluation
- Native skills, tools, registries, mission contracts, reviewed delivery and receipts

| Concern | Boundary |
|---|---|
| Data and responsibility | Native workspace, business agent and work identities, missions, tasks, runs, approvals, budget reservations, work outputs and receipts. Workrooms compose experiences, never grant permissions. |
| Architectural exclusion | Owns native execution and business authority; not an IdP, shared model gateway, independent training runtime, or a duplicate memory service. |
| Existing Company scope | Current alpha/development includes workspaces, projects, goals, tasks, missions, agent profiles, scoped grants, Skills, configuration history, reviewed delivery and native work authority. Exact availability follows FEATURES and acceptance records; SuperAgents and Workroom Builder are target capabilities. |
| New work required | Complete P00; reconcile MASTER-P02–P11 with Workrooms; freeze narrow external ports; retain native memory until ECO-03 qualifies. |
| Dependencies and deployment independence | Native profile works without companion products; optional adapters for Gateway, Security Fabric, Context Engine and Model Engine. |
| Separation and acceptance | P00 readiness and exact-candidate checks; stable ports; no duplicate execution authority; second consumer for extracted modules. |
| Data and config migration | Keep all existing rows and configuration in place. If a separate adapter becomes necessary, introduce versioned config revisions and explicit scope mapping; no repository transfer or source copy. |
| Security | Current grants, scope, approval, budget, cancellation, dispatch and receipt checks remain native. A companion decision can only narrow authority. |
| Compatibility | Versioned API/events, pinned adapter and schema capability matrix; preserve old behavior through explicit compatible profiles; no implicit downgrade. |
| Rollback | Disable a newly configured optional adapter by reviewed configuration; preserve queued work, cost, revocation and receipts; required-policy failure blocks protected work. |

Reference candidates: [Canonical feature inventory](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/FEATURES.md), [native architecture](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/ARCHITECTURE.md).

## Security Fabric

**Current status:** Architecture and documentation only; no runtime or verified security coverage.

### Target feature architecture
- Centralized policy and access management; AI and non-human identity; RBAC, ABAC, ReBAC and JIT access
- Policy Control Plane (PAP/PDP/PIP/PEP); versioned bundles, access reviews and revocation
- Runtime and Agent security; MCP/A2A and model security; prompt injection defense and guardrails
- Data security/DLP; secrets integration; AI supply-chain scanning; sandbox security
- Security evaluation and authorized red teaming; threat detection, posture, audit, compliance and governance

| Concern | Boundary |
|---|---|
| Data and responsibility | Policy revisions, distributions, security findings, decision and enforcement evidence, review workflows. IdP owns authentication; native applications own grants and resource authority. |
| Architectural exclusion | Policy Control Plane is one subsystem, not the whole product. Deterministic PEPs enforce policy at action boundaries; model/Agent decisions cannot confer authority. |
| Existing Company scope | Company has native permissions, constitution, scope, grants, audit/evidence and approval mechanisms; GOV-01–07 is a proposed workstream, not standalone Security Fabric. |
| New work required | Reference threat model, PDP adapter and distributed enforcement contracts; policy admin, security posture, model/data/supply-chain checks, sandbox and protocol adapters. |
| Dependencies and deployment independence | Existing OIDC/IdP, policy engines and scanners; standalone consumers can use supported PEPs without Company. |
| Separation and acceptance | GOV-01–07 mapping; two independently governed consumers; actual invocation auth, negative/revocation/outage/rollback tests; versioned policy and audit; license/security review. |
| Data and config migration | Do not move native grants; import only reviewed policy/config snapshots and findings with provenance; validate issuer/subject and policy IDs; shadow before enforcement; explicit profile promotion. |
| Security | Native deny and required deterministic checks prevail. Reject stale, forged, unknown or missing decisions; redaction and separation of duties; authorized lab evaluation only. |
| Compatibility | Versioned API/events, pinned adapter and schema capability matrix; preserve old behavior through explicit compatible profiles; no implicit downgrade. |
| Rollback | Reviewed previous compatible policy bundle; never revive revoked access, restore unsafe credentials or undo effects. Required external policy fails closed. |

Reference candidates: [OPA](https://www.openpolicyagent.org/), [Cerbos](https://www.cerbos.dev/), [Cedar](https://www.cedarpolicy.com/), [OpenFGA](https://openfga.dev/), [Keycloak](https://www.keycloak.org/), [AuthZEN](https://openid.net/wg/authzen/), [Envoy](https://www.envoyproxy.io/), [ToolHive](https://github.com/stacklok/toolhive), [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails), [Guardrails AI](https://github.com/guardrails-ai/guardrails).

## AI Gateway

**Current status:** Architecture and documentation only; no deployed gateway or verified interoperability.

### Target feature architecture
- LLM, MCP and A2A gateway; protocol interoperability and capability/version negotiation
- Provider management, model routing, load balancing, virtual keys, quotas and rate limits
- Tool and MCP registry, Virtual MCP, connectivity management and endpoint credential references
- Usage accounting, streaming/cancellation, correlation and gateway observability; Security Fabric adapters

| Concern | Boundary |
|---|---|
| Data and responsibility | Provider and endpoint configurations, route revisions, protocol catalog, key references, gateway quotas, request/transport receipts and observed usage. |
| Architectural exclusion | Route selection is not permission. Owns only the gateway's transport state, never native Agent execution, task status, budget reservation or IdP. |
| Existing Company scope | Company has configured model profiles, native registry/scoped grants and bounded MCP/interoperability development; existing native work stays under its own cards. |
| New work required | Evaluate reuse of LiteLLM, ContextForge and agentgateway; select supported transport adapters; normalize usage and unknown outcomes; implement only verified gaps. |
| Dependencies and deployment independence | One or more qualified model/tool endpoints; standalone clients; optional Security Fabric; no mandatory Company, Memory or Model Engine. |
| Separation and acceptance | Independent client + Company integration; version-pinned provider and MCP read; A2A only after conformance; timeout/unknown/retry, quota and isolation receipts. |
| Data and config migration | Inventory current endpoint identities, credential references, provider limits and receipts; import reviewed routes with tenant mapping; shadow routing; no plaintext key migration or double accounting. |
| Security | Verify audience, endpoint allowlist, actual tool invocation and network/egress policy; credential store references only; enforce quota before dispatch. |
| Compatibility | Versioned API/events, pinned adapter and schema capability matrix; preserve old behavior through explicit compatible profiles; no implicit downgrade. |
| Rollback | Restore compatible route revision and drain in-flight work; preserve receipts; ambiguous sends remain unknown, no automatic replay of effects. |

Reference candidates: [LiteLLM](https://github.com/BerriAI/litellm), [ContextForge](https://github.com/IBM/mcp-context-forge), [agentgateway](https://agentgateway.dev/).

## Context Engine

**Current status:** Future concept; native Company Memory remains the implementation authority.

### Target feature architecture
- Native memory and knowledge management; context engineering, compilation and compression
- Short/long-term, episodic, semantic and procedural memory; organizational memory
- Hybrid retrieval, RAG, GraphRAG, KAG, CAG, temporal knowledge graphs
- Memory lifecycle, provenance, scope, retention/erasure and governed learning

| Concern | Boundary |
|---|---|
| Data and responsibility | Only explicitly migrated source copies, scoped memory entries, versions, embeddings/indexes, graph projections, context manifests and lifecycle evidence; origin owns business records and live grants. |
| Architectural exclusion | No duplicate memory ledger or second executor. Memory cannot grant tool access, budget, or action authority; context assembly is an authorized data operation. |
| Existing Company scope | Native source/knowledge and reviewed memory capabilities under M2/M7; 80-card Native Memory plan plus 14 gates preserves proposed architecture and mapping. |
| New work required | Complete native plan; define versioned retain/recall/context/forget API, prove independent consumer and portable storage/profile. |
| Dependencies and deployment independence | Origin authorization and versioned source references; qualified retrieval/storage engines; optional Gateway and policy integration. |
| Separation and acceptance | Native Memory evidence; scoped hybrid retrieval and quality measures; independent consumer; access revocation, derived disclosure, export/import, erasure and recovery. |
| Data and config migration | Inventory source/revision/grant/retention mapping; snapshot with checksums and tombstones; migrate derived state by explicit ownership; shadow reads with provenance parity, then reviewed single-writer cutover. |
| Security | Reauthorize at retrieval and consumption, tenant/scope/retention filters, no cross-scope caches, tainted content remains data; enforce erasure across projections/backups. |
| Compatibility | Versioned API/events, pinned adapter and schema capability matrix; preserve old behavior through explicit compatible profiles; no implicit downgrade. |
| Rollback | Return reads to native profile only if current grants, revisions and tombstones are synchronized; reconcile writes and preserve deletion; no resurrection of erased data. |

Reference candidates: [Native Memory program](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/memory/README.md) (Hindsight, Mem0, Zep/Graphiti, Letta, Cognee and GBrain research).

## Model Engine

**Current status:** Future concept; no training, serving or release is claimed.

### Target feature architecture
- Dataset engineering, versioning, rights and quality; experiment tracking
- Reproducible training, distributed training, fine-tuning, LoRA/QLoRA/SFT and preference optimization
- Model evaluation, benchmarking and Model Arena; quantization, distillation and optimization
- Model registry/artifacts, lineage and controlled promotion; serving, local inference, GPU resource management and monitoring

| Concern | Boundary |
|---|---|
| Data and responsibility | Dataset snapshots, experiment/job/checkpoint and model artifact identities, digests, lineage, evaluation and serving revision metadata. Infrastructure scheduler owns physical resource authority. |
| Architectural exclusion | Not a new training/inference engine, Kubernetes replacement or Agent runtime. Company may request scoped jobs; Gateway owns inference traffic routing. |
| Existing Company scope | Company model profiles, model routing/evaluation planning and Agent Arena overlap in MASTER-P06. Keep Agent evaluation in Company; model-lifecycle evaluation belongs here; exchange versioned metrics. |
| New work required | Integrate existing local training, tracking, registry and serving tools; qualify rights/lineage, reproducibility, isolated GPU profiles, evaluation and promotion; no new model engine from scratch. |
| Dependencies and deployment independence | Qualified storage, schedulers and training/serving backends; independently useful ML operators; optional Gateway, Security Fabric, Company. |
| Separation and acceptance | Reproducible small local lifecycle; rights and digest verification; resource isolation, cancellation, registry/serving rollback; standalone consumer and evidence. |
| Data and config migration | Start with a synthetic dataset and new jobs; import external metadata and immutable digests only after rights checks; export artifacts and version config; no migration of Company task state. |
| Security | Validate dataset/weight rights, untrusted model artifacts and deserialization; isolate workloads, secrets and GPU quotas; review promotion and serving access. |
| Compatibility | Versioned API/events, pinned adapter and schema capability matrix; preserve old behavior through explicit compatible profiles; no implicit downgrade. |
| Rollback | Pin prior approved serving digest; cancel/drain jobs, keep lineage/checkpoints and costs, quarantine artifacts; never claim an already performed training job was undone. |

Reference candidates: [Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama), [KServe](https://kserve.github.io/website/).

## Platform coordination

Platform owns public integration contracts, compatibility metadata and optional distribution definitions; no business database, policy engine, runtime or global orchestrator. Each product must remain usable independently. CloudOps, DataOps, DevOps, SecOps and AgentOps are cross-domain experiences, not new independent products.
