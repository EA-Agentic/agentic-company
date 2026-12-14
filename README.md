<div align="center">

<img src="docs/assets/oss-hero.svg" alt="Agentic Company — build, run, govern and evolve AI-powered organizations" width="100%">

[![License](https://img.shields.io/badge/license-Apache--2.0-357a70)](LICENSE) [![Status](https://img.shields.io/badge/status-alpha-d9a441)](docs/PUBLIC_READINESS.md) [![Deployment](https://img.shields.io/badge/deployment-self--hosted-357a70)](docs/DEPLOYMENT.md)

[Quickstart](#quickstart) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Documentation](#documentation) · [Contributing](CONTRIBUTING.md)

</div>

## What is Agentic Company?

**A self-hosted, native-first operating platform for building and running AI-powered organizations.**

Create a workspace, define business goals, organize human and AI specialists, delegate scoped work, and review the actual results. Agentic Company aims to connect planning, execution, evidence and governance in one system rather than leaving critical work inside disconnected chat histories.

Our guiding principle: **a fluent completion report is not proof of completion.** A model response, a completed business task, verified evidence, an approved deliverable and an external effect are distinct facts.

> **Alpha — under active development; not production-ready.** This is the public release branch; the active candidate and newer plans live on [develop](https://github.com/ehsanasadi72/agentic-company/tree/develop). The architecture and roadmap below distinguish current capabilities from the planned platform. No production release or complete protocol compatibility is implied.

## Why Agentic Company?

| Challenge | Our approach |
| --- | --- |
| Agents generate plausible reports without completing work | Contract-bound missions, explicit tasks and criterion-linked evidence |
| Tools, model calls and costs are difficult to govern | Scoped grants, reviewed effects, model budgets and auditable receipts |
| Knowledge and configuration disappear into chat histories | Versioned knowledge, skills and configuration with inspectable provenance |
| Domain applications duplicate their agent infrastructure | A shared native Core with a planned App SDK and specialized Studios |
| Hosted or framework-specific execution limits independence | Self-hosted software, configurable model connections and optional protocol adapters |

## Product preview

<img src="docs/assets/workshop-board.webp" alt="Historical Local workshop sample work board" width="100%">

*Historical screenshot of the fictional workshop sample, not the planned redesign or evidence of current-head acceptance.* [Workspace walkthrough](docs/WORKSPACE.md) · [Mobile screenshot](docs/assets/workshop-mobile.webp) · [Sample video](docs/assets/workshop-demo.mp4)

## Capabilities

| Area | Alpha / development direction |
| --- | --- |
| Workspace &amp; Team | Projects, Goals, Tasks, dependencies, Missions, Agent profiles and human review |
| Assistant &amp; Work | Configured model-backed replies, consultations, work items, reports and evidence |
| Native execution | Bounded admission, worker roles, Run inspection, scoped tools and effect-specific review; broader orchestration is in development |
| Knowledge &amp; Skills | Versioned sources and skills, scoped retrieval and provenance; comprehensive native memory is planned |
| Model &amp; AgentOps | Configurable model profiles, declared limits, usage and budgets; advanced routing and Arena are planned |
| Security &amp; identity | Workspace roles, experimental OIDC deployment, audit and session management; production qualification remains open |
| Ecosystem &amp; GitOps | Approved MCP catalog discovery and evolving native versioning; broader MCP/A2A/ACP, registries and reviewed release workflows remain staged |

See the [capability inventory](docs/FEATURES.md), [public readiness](docs/PUBLIC_READINESS.md) and [active development evidence](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/acceptance) before relying on any capability.

## Architecture

<img src="docs/assets/program-architecture.svg" alt="Native-first target architecture from mission contract to verified delivery" width="100%">

*Core target architecture, not a deployed topology.*

The existing application uses React/Vite, FastAPI, PostgreSQL and explicit worker roles. The native platform owns the work lifecycle and authority; model providers supply inference and tools supply explicitly authorized capabilities. External protocols do not become a second executor or authorization system.

The target lifecycle is:

```mermaid
flowchart LR
  A[Requested outcome] --> B[Reviewed mission contract]
  B --> C[Coverage-checked task plan]
  C --> D[Bounded native execution]
  D --> E[Exact output and evidence]
  E --> F{Independent review}
  F -->|Accepted| G[Verified delivery]
  F -->|Rework| C
```

*Target lifecycle; individual runtime slices and gates have separate evidence.*

[Current architecture](docs/ARCHITECTURE.md) · [Execution assurance](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/EXECUTION_ASSURANCE.md) · [Protocol interoperability](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/INTEROPERABILITY.md)

## A platform for specialized AI products

<img src="docs/assets/oss-studio-architecture.svg" alt="Planned shared Core, App Platform and Studio Framework architecture" width="100%">

The master program extends the Core with a versioned Application Platform and SDK, a reusable Studio Framework and installable domain-specific products. Studios own their domain logic and presentation, while the Core retains work, identity, authorization, budgets and evidence.

| Planned Studio | Intended focus |
| --- | --- |
| **WebOps** | Website management, SEO, content, reporting and reviewed publication; first vertical |
| **Creative** | Asset management, product imagery, creative briefs and review |
| **Android Engineering** | Repository workflows, isolated build/test and release evidence |
| **CloudOps** | Cloud/Kubernetes inventory, diagnostics, incident analysis and approved changes |
| **DataOps** | Catalog, data quality, pipelines and governed analytics |
| **Commerce** | Catalog, content, inventory analytics and reviewed updates |

These are planned products, not available installations. Public executable marketplaces, SaaS billing and unrestricted third-party code remain separate product/security decisions.

[App & Studio architecture](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/plan/master/ARCHITECTURE.md)

## Model providers and interoperability

The platform is designed to avoid dependence on a single model vendor. Optional model connections use operator-controlled endpoints and credentials, declared limits/pricing and reviewed spending. The keyless sample needs no model account.

We welcome collaboration on provider integrations (including Kimi), reproducible agent benchmarks, token efficiency, context management, and standards-based interoperability. A provider-specific integration or performance claim requires actual validation; no vendor sponsorship or partnership is asserted.

- [Configure a model](docs/MODEL_CONNECTIONS.md)
- [MCP catalog](docs/MCP_CATALOG.md)
- [Protocol roadmap](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/INTEROPERABILITY.md)

## Quickstart

Prerequisites: Linux x86-64, Git, Docker Engine with Compose 2.24+, Python 3.12+ and Make.

```bash
git clone https://github.com/ehsanasadi72/agentic-company.git
cd agentic-company
make local-init
make local-doctor
make local-up
make local-smoke
python3 scripts/demo_workspace.py
```

Open the printed **Sample tasks** link and follow the fictional workshop from draft to review. Try the software preview scenario with:

```bash
python3 scripts/demo_workspace.py --scenario software
```

Use `make local-down` to stop the services while retaining data. For the active candidate, use the [develop branch](https://github.com/ehsanasadi72/agentic-company/tree/develop) and its matching instructions. Do not deploy the alpha as a production service without qualification.

[Deployment and troubleshooting](docs/DEPLOYMENT.md) · [First workspace](docs/WORKSPACE.md) · [Model setup](docs/MODEL_CONNECTIONS.md)

## Roadmap

The original 171-card M0–M9 program covers Foundation, Workspace UX, Verified Execution, Team & Identity, Automation, Workspace GitOps, Protocols & Ecosystem, Evaluation & Memory, Production Readiness and Release & Adoption.

<img src="docs/assets/program-roadmap.svg" alt="Original M0–M9 program roadmap" width="100%">

The [master development program](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/plan/master) (recorded 2026-12-14) coordinates the next stages:

| Phase | Program |
| --- | --- |
| P00 | Original Agentic Company Core |
| P01 | Native Memory Engine |
| P02 | SuperAgent Harness |
| P03 | Advanced Multi-Agent Orchestration |
| P04 | Advanced Workbench and Computer Use |
| P05 | Advanced Workflow and Automation |
| P06 | Agent Arena and Intelligent Model Routing |
| P07 | UI/UX and Product Redesign |
| P08 | Messaging Gateway |
| P09 | Agentic Application Platform and SDK |
| P10 | Studio Framework and Builder |
| P11 | Specialized Studios and Marketplace |

P00 readiness is the boundary for dependent expansion. The supplemental [Native Memory program](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/plan/memory) contains 80 development cards and 14 gates; the [Product Design program](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/design/next) contains 64 development cards and 12 gates. Nine additional expansion phases contain 55 high-level work packages. These overlapping plans must not be added into one completion percentage.

**Track progress:** [canonical roadmap](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/PROGRAM_ROADMAP.md) · [master roadmap](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/plan/master/ROADMAP.md) · [development closure matrix](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/FINAL_DEVELOPMENT_COMPLETION_REPORT.md). Source-start coverage, independent acceptance and release readiness are distinct.

## Documentation

| Topic | Guide |
| --- | --- |
| Getting started | [Deployment](docs/DEPLOYMENT.md), [Workspace](docs/WORKSPACE.md) |
| Models and tools | [Model connections](docs/MODEL_CONNECTIONS.md), [MCP catalog](docs/MCP_CATALOG.md) |
| Architecture | [Architecture](docs/ARCHITECTURE.md), [master architecture](https://github.com/ehsanasadi72/agentic-company/tree/develop/docs/plan/master/ARCHITECTURE.md) |
| Operations and security | [Operations](docs/OPERATIONS.md), [Security](SECURITY.md), [Public readiness](docs/PUBLIC_READINESS.md) |
| Development | [Repository guide](AGENTS.md), [Roadmap](https://github.com/ehsanasadi72/agentic-company/blob/develop/docs/plan/PROGRAM_ROADMAP.md), [Changelog](CHANGELOG.md), [Releasing](docs/RELEASING.md) |
| Historical status | [README archive](docs/plan/README_HISTORY_MAIN_20261214.md) |

## Contributing & collaboration

Agentic Company is an open-source project in active development. Contributions are welcome, especially reproducible bug reports, documentation, provider compatibility, MCP interoperability, evaluation fixtures, accessibility and self-hosted deployment feedback.

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md), then discuss a scoped change in [GitHub Issues](https://github.com/ehsanasadi72/agentic-company/issues). Keep actual evidence separate from plans. Do not publish credentials or private deployment information.

We are interested in collaborations with model providers, open-source infrastructure teams, research communities and early adopters who want to build reliable, governable agentic systems. Support in model access, infrastructure, testing and technical feedback can help advance the public roadmap. No partnership or funding is claimed.

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE).

---

<p align="center"><strong>Build. Run. Govern. Evolve.</strong></p>
