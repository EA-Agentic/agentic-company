<img src="assets/cover.jpg" alt="Model Engine · proposal" width="100%" />

# Track a model from data to deployment

Connect a deployed model revision to the dataset, training run and evaluation that produced it.

**Model Engine · Design proposal** · This repository has no installable service yet. [Explore the working Company alpha](https://github.com/EA-Agentic/company/tree/develop).

[Architecture](#architecture) · [Verification example](#verification-example) · [Roadmap](#roadmap) · [Contributing](#contributing)

## Which model answered yesterday?

After a rollout, the same prompt produces a different answer. Start with the serving revision, follow the artifact digest to its training job and compare the evaluation with the previous version.

Restoring the previous serving revision should preserve the newer experiment, its metrics and the cost of the run.

## Architecture

<img src="assets/map.svg" alt="The proposed model workflow connects data snapshots, training checkpoints, evaluation and approved deployments. Operators can restore the previous version." width="100%" />

### How can a release be traced?

- **Dataset.** Record the snapshot, permitted use and checksum of the training input.
- **Experiment.** Link the training configuration and checkpoint to the evaluation results and artifact digest.
- **Serving.** Pin the deployed revision and retain the previous mapping so an operator can restore it.

## Verification example

Use a small synthetic dataset with recorded rights and checksums. Reproduce the evaluation, cancel a job and verify that an independent client can use the restored revision.

**Evidence to keep** — Dataset checksum, training run, artifact digest, evaluation and active revision.

[Review model ownership](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md) · [Proposed interface](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md)

## Roadmap

<img src="assets/plan.svg" alt="01 — Prepare synthetic data — Record its version and origin. 02 — Train and evaluate — Link scores to a specific build. 03 — Rehearse rollback — Restore the prior serving version." width="100%" />

[Full plan and acceptance criteria](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md) · Stages depend on verification. Release dates are open.

<details>
<summary>Design notes and technologies under consideration</summary>

- [Reference engine evaluation](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/research/REFERENCE_ENGINES.md)
- [Product boundaries](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md)
- [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

Candidates for comparison include [Hugging Face](https://huggingface.co/docs), [MLflow](https://mlflow.org/docs/latest/), [Unsloth](https://github.com/unslothai/unsloth), [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [Ollama](https://github.com/ollama/ollama) and [KServe](https://kserve.github.io/website/). No integration or license choice is implied.

</details>

## Contributing

Describe a small reproducibility test using data you have permission to share.

[Open an issue](https://github.com/EA-Agentic/company/issues) · [Contributor guide](https://github.com/EA-Agentic/company/blob/develop/CONTRIBUTING.md) · [Private security reports](https://github.com/EA-Agentic/company/blob/develop/SECURITY.md)

---

[EA Agentic](https://github.com/EA-Agentic) · [Integration contracts](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/INTEGRATION_CONTRACTS.md) · [Earlier overview](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/docs/plan/ecosystem/readmes/model-engine/README.md)
