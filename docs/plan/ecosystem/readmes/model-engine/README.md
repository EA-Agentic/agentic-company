<div align="center">

<img src="assets/hero.svg" alt="Model Engine — Build, evaluate and serve models." width="100%" />

[EA Agentic](https://github.com/EA-Agentic) · [Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Model Engine

**Build, evaluate and serve models.** Reproducible datasets, jobs and artifact lineage. Part of the EA Agentic ecosystem.

> **Status: future product concept.** This repository documents the intended product. It has no installable runtime, published release or verified integration. Current Company capabilities belong to the canonical native application.

## Start here

Start with [reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md) and [architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md). Propose a pinned synthetic dataset-to-serving fixture with rights, lineage and rollback evidence; no standalone runtime is available.

## Problem and direction

Model experimentation needs traceable datasets, artifacts and promotion decisions without duplicating established schedulers or training and serving engines.

## Architecture

<img src="assets/architecture.svg" alt="Model Engine proposed conceptual architecture; The infrastructure scheduler owns physical resource authority." width="100%" />

| Target capability | Intended scope |
| --- | --- |
| Dataset and training | Rights, dataset snapshots, experiments, fine-tuning and checkpoint lineage |
| Evaluation and registry | Metrics, artifact digests, optimization and reviewed promotion |
| Serving lifecycle | Pinned serving revisions, resource quotas, cancellation and rollback |

**Owns:** Dataset snapshots, experiment/job/checkpoint and model artifact identities, digests, metrics and serving revisions.

**Does not own:** Physical scheduler authority, native Agent execution, Agent evaluation or gateway traffic routing.

The infrastructure scheduler owns physical resource authority. Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates (not integrations):** [Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama), [KServe](https://kserve.github.io/website/). Evaluate exact versions, licenses, fit and failure behavior before reuse.

## Roadmap

1. Reproducible synthetic local dataset-to-serving lifecycle.
2. Qualify training/fine-tuning, evaluations and registry lineage.
3. Qualify resource management and standalone serving, then optional Gateway integration.

**Separation gate:** Reproducible small local lifecycle; rights and digest verification; resource isolation, cancellation, registry/serving rollback; standalone consumer and evidence. **Rollback:** Pin prior approved serving digest; cancel/drain jobs, keep lineage/checkpoints and costs, quarantine artifacts; never claim an already performed training job was undone.

## Ecosystem

| Product | Responsibility | Status |
| --- | --- | --- |
| [Agentic Company](https://github.com/EA-Agentic/company) | Native work, identities, Agents, reviews and evidence | Alpha; see exact candidate |
| [AI Gateway](https://github.com/EA-Agentic/gateway) | Model, tool and protocol connectivity | Architecture concept |
| [Security Fabric](https://github.com/EA-Agentic/security-fabric) | Policy, access and security evidence | Architecture concept |
| [Context Engine](https://github.com/EA-Agentic/context-engine) | Governed context and memory lifecycle | Future concept |
| [Model Engine](https://github.com/EA-Agentic/model-engine) | Dataset, training, evaluation and serving lifecycle | Future concept |

## Contributing

Start with the [canonical ecosystem program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/README.md), [proposed contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [Company contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md). Use the [canonical issue tracker](https://github.com/EA-Agentic/company/issues) for a scoped proposal with source, ownership, failure cases and verification requirements. Do not expose credentials or private deployment information; use the [canonical security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md) for sensitive reports.

No sponsor, funding, partnership or production readiness is asserted. This repository publishes design documentation; a separate source license and implementation release require review.

[Brand and public presentation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/README.md) · [Public project readiness](https://github.com/EA-Agentic/company/blob/develop/docs/plan/funding/READINESS.md)
