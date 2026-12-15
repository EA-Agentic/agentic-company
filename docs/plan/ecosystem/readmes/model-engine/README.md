<div align="center">

<img src="assets/hero.svg" alt="Model Engine — The local and self-hosted model lifecycle." width="100%" />

[EA Agentic Platform](https://github.com/EA-Agentic/platform) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing-and-collaboration)

</div>

# Model Engine

**The local and self-hosted model lifecycle.**

Part of **EA Agentic Platform** — a self-hosted, provider-independent, open-source ecosystem vision.

> **Current status:** Future concept; no training, serving or release is claimed. This describes target capabilities, not available software, verified interoperability or production readiness.

## Vision and mission

Train and evolve AI and agentic systems through scoped, independently usable infrastructure. Dataset snapshots, experiment/job/checkpoint and model artifact identities, digests, lineage, evaluation and serving revision metadata. Infrastructure scheduler owns physical resource authority.

## Problem statement

Fragmented systems can obscure ownership, provenance, lifecycle and authority. Not a new training/inference engine, Kubernetes replacement or Agent runtime. Company may request scoped jobs; Gateway owns inference traffic routing. The goal is to reuse proven components and make boundaries explicit rather than create a distributed monolith.

## Architecture

<img src="assets/architecture.svg" alt="Model Engine conceptual architecture" width="100%" />

Not a new training/inference engine, Kubernetes replacement or Agent runtime. Company may request scoped jobs; Gateway owns inference traffic routing. Validate dataset/weight rights, untrusted model artifacts and deserialization; isolate workloads, secrets and GPU quotas; review promotion and serving access.

## Feature architecture (target)

- Dataset engineering, versioning, rights and quality; experiment tracking
- Reproducible training, distributed training, fine-tuning, LoRA/QLoRA/SFT and preference optimization
- Model evaluation, benchmarking and Model Arena; quantization, distillation and optimization
- Model registry/artifacts, lineage and controlled promotion; serving, local inference, GPU resource management and monitoring

## Product boundaries and native integrations

Dataset snapshots, experiment/job/checkpoint and model artifact identities, digests, lineage, evaluation and serving revision metadata. Infrastructure scheduler owns physical resource authority. Qualified storage, schedulers and training/serving backends; independently useful ML operators; optional Gateway, Security Fabric, Company. Company model profiles, model routing/evaluation planning and Agent Arena overlap in MASTER-P06. Keep Agent evaluation in Company; model-lifecycle evaluation belongs here; exchange versioned metrics. Reference candidates: [Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama), [KServe](https://kserve.github.io/website/). All external integrations are proposed and require qualification.

## Roadmap

1. Reproducible synthetic local dataset-to-serving lifecycle.
2. Qualify training/fine-tuning, evaluations and registry lineage.
3. Qualify resource management and standalone serving, then optional Gateway integration.

Separation gate: Reproducible small local lifecycle; rights and digest verification; resource isolation, cancellation, registry/serving rollback; standalone consumer and evidence. Rollback: Pin prior approved serving digest; cancel/drain jobs, keep lineage/checkpoints and costs, quarantine artifacts; never claim an already performed training job was undone.

## Ecosystem relationship

| Product | Mission | Current status |
|---|---|---|
| [Agentic Company](https://github.com/EA-Agentic/company) | Build and run | Namespace pointer; canonical alpha |
| [Security Fabric](https://github.com/EA-Agentic/security-fabric) | Secure and govern | Concept only |
| [AI Gateway](https://github.com/EA-Agentic/gateway) | Connect and route | Concept only |
| [Context Engine](https://github.com/EA-Agentic/context-engine) | Remember and reason | Concept only |
| [Model Engine](https://github.com/EA-Agentic/model-engine) | Train and evolve | Concept only |

Each product is intended to be useful independently. Native integrations use versioned APIs/events, scoped identities, telemetry and explicit compatible profiles. No shared writable database or mandatory dependency on every product.

## Contributing and collaboration

Review the [canonical ecosystem plan](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/README.md), [integration contracts](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [separation roadmap](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md). Propose focused changes with a source-backed design, ownership, failure/security and migration considerations. This namespace does not create a new development backlog. No partnership, funding, release or validated integration is claimed. New source licensing must be recorded before implementation publication.
