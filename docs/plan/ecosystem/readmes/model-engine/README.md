<div align="center">

<img src="assets/readme-v3-hero.svg" alt="Model Engine" width="100%" />

[Start here](#start-here) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

# Make model lifecycle reproducible

A future model-lifecycle layer intended to keep dataset rights, experiment artifacts, evaluation and serving revisions traceable.

> **Future product concept.** No installable runtime, published release or verified integration. Current Company capabilities belong to the [canonical alpha](https://github.com/EA-Agentic/company).

## Start here

- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Product boundaries](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

## Architecture

<p align="center"><img src="assets/readme-v3-architecture.svg" alt="Target path: pinned datasets, experiments and lineage, reviewed serving revisions" width="540" /></p>

**Proposed capabilities**

- **Datasets and training:** rights, snapshots, experiments, fine-tuning and checkpoint lineage.
- **Evaluation and registry:** metrics, digests, optimization and reviewed promotion.
- **Serving lifecycle:** pinned revisions, quotas, cancellation and rollback.

**Owns:** Dataset snapshots, experiment/job/checkpoint and model artifact identities, metrics, digests and serving revisions.

**Does not own:** Physical scheduler authority, native Agent execution/evaluation or Gateway traffic routing. Infrastructure schedulers own physical resources.

Versioned API/event contracts, scoped service identities, tested failure behavior and independent deployment are prerequisites. No shared writable database.

**Reference candidates, not integrations:** [Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama) and [KServe](https://kserve.github.io/website/). Evaluate pinned versions, licensing, fit and failure behavior before reuse.

## Roadmap

<p align="center"><img src="assets/readme-v3-roadmap.svg" alt="Model Engine concept stages dated 16 December 2026; release dates TBD" width="540" /></p>

**Plan snapshot: 16 December 2026.** Prove a synthetic local dataset-to-serving lifecycle; qualify training/evaluation and registry lineage; then resource control and standalone serving.

**Qualification and rollback:** Rights and digest verification, resource isolation, cancellation, registry/serving rollback and standalone consumer evidence. Retain costs and lineage; never claim an already run training job was undone.

## Contributing

- **Report a reproducible issue or propose a contract:** [Company issues](https://github.com/EA-Agentic/company/issues) and [contribution guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md).
- **Review integration boundaries:** [contract specifications](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) and [product ownership](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md).
- **Report sensitive issues privately:** [security policy](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md).

No partnership, funding or production readiness is asserted. Concept documentation has no separately approved source license or implementation release.

[EA Agentic](https://github.com/EA-Agentic) · [Canonical roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · [Previous detailed README](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/model-engine/README.md)
