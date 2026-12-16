<div align="center">

<img src="docs/assets/oss-hero.svg" alt="Agentic Company — build, run, govern and evolve AI-powered organizations" width="100%">

[![License](https://img.shields.io/badge/license-Apache--2.0-357a70)](LICENSE) [![Status](https://img.shields.io/badge/status-alpha-d9a441)](docs/PUBLIC_READINESS.md) [![Deployment](https://img.shields.io/badge/deployment-self--hosted-357a70)](docs/DEPLOYMENT.md)

[Quickstart](#quickstart) · [Readiness](docs/PUBLIC_READINESS.md) · [Architecture](#architecture) · [Atlas](docs/plan/ecosystem/branding/ATLAS.md) · [Workrooms](#composable-workrooms) · [Roadmap](#roadmap) · [Documentation](#documentation) · [Contributing](CONTRIBUTING.md)

</div>

## What is Agentic Company?

**A self-hosted, native-first operating platform for building, running and governing AI-powered organizations.**

Create a Workspace, define outcomes, organize human and AI specialists, delegate scoped work, and review the actual results. Our target is a composable platform where teams can assemble their own **Workrooms** from shared capabilities while one native Core governs execution, identity, cost and evidence.

Our guiding principle: **a fluent completion report is not proof of completion.** A model response, a completed business task, verified evidence, an approved deliverable and an external effect are distinct facts.

> **Alpha — under active development; not production-ready.** This branch contains the active development candidate. The architecture and roadmap below distinguish current capabilities from the planned platform. No production release or complete protocol compatibility is implied.

## Why Agentic Company?

| Challenge | Our approach |
| --- | --- |
| Agents generate plausible reports without completing work | Contract-bound missions, explicit tasks and criterion-linked evidence |
| Tools, model calls and costs are difficult to govern | Scoped grants, reviewed effects, model budgets and auditable receipts |
| Knowledge and configuration disappear into chat histories | Versioned knowledge, skills and configuration with inspectable provenance |
| Domain applications duplicate their agent infrastructure | One shared native Core, reusable domain modules and composable Workrooms (target) |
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
| Security &amp; identity | Workspace roles, experimental OIDC deployment, audit and session management; centralized policy/access management and external PDP adapters are planned |
| Ecosystem &amp; GitOps | Operator-approved MCP discovery, bounded argument-free remote reads and grant-scoped inbound native MCP JSON paths in development; broader MCP/A2A/ACP, general interoperability, registries and release workflows remain staged |

See the [capability inventory](docs/FEATURES.md), [public readiness](docs/PUBLIC_READINESS.md) and [active development evidence](https://github.com/EA-Agentic/company/tree/develop/docs/acceptance) before relying on any capability.

Mission completion binds [criterion-linked evidence](docs/acceptance/assets/criterion-evidence-boundary/README.md) to the approved Task, artifact and test revision.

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

[Current architecture](docs/ARCHITECTURE.md) · [Execution assurance](https://github.com/EA-Agentic/company/blob/develop/docs/plan/EXECUTION_ASSURANCE.md) · [Protocol interoperability](https://github.com/EA-Agentic/company/blob/develop/docs/plan/INTEROPERABILITY.md)

## Composable Workrooms

**One Company. One Core. Unlimited Workrooms.** This is the target product direction, not a claim that the Builder or domain modules are available today.

<img src="docs/assets/oss-workroom-architecture.svg" alt="Target Workroom architecture: Workspace, Builder, capability ecosystem, native Core and governed integrations" width="100%">

A Workroom is a customizable work environment inside a Workspace — pages, dashboards, forms, Agents, workflows, data views and tools composed from shared capabilities. It is not a separate application runtime, tenant or permission boundary. Core work and native identities remain authoritative.

### Build the environment you need

| Entry point | Intended experience |
| --- | --- |
| AI-assisted Builder | Describe an outcome and receive a reviewable Workroom definition assembled from available modules |
| Visual Builder | Configure navigation, pages, components, dashboards, forms and authorized resource bindings |
| Developer SDK | Implement and version new domain modules, capabilities, connectors and approved UI components |
| Templates & Solutions | Start from curated environments, customize them and compose capabilities across domains |

<img src="docs/assets/oss-capability-reuse.svg" alt="Planned shared module and capability reuse across WebOps, Creative and Commerce Workrooms" width="100%">

Develop a reusable capability once when its semantics match; keep specialized domain logic in its owning module. Module installation, Workroom publication and execution grants are distinct. Every actual operation remains subject to live scope, budget, review and audit.

### Example Workrooms and solutions

| Planned template | Example reusable capabilities |
| --- | --- |
| WebOps | Website management, SEO, content, reporting, reviewed publication |
| Creative | Asset catalog, image variants, briefs, provenance and review |
| CloudOps | Cloud/Kubernetes inventory, diagnostics, scoped change proposals |
| DataOps | Data catalog, quality checks, pipelines and governed analytics |
| Engineering | Repository workflows, isolated code/build/test and release evidence |
| Commerce | Catalog, inventory analytics, media and reviewed updates |
| Digital Agency | Compose WebOps + Creative + Analytics + infrastructure in one environment |

These are reference compositions, not separately deployed Studios. A genuinely new domain operation requires a real module implementation; a Builder cannot manufacture missing capabilities.

### One Mission, multiple capabilities

<img src="docs/assets/oss-cross-workroom-mission.svg" alt="Illustrative online-store Mission fans out to reusable infrastructure, media, website and commerce tasks and returns evidence for review" width="100%">

An Agent may coordinate authorized capabilities surfaced in different Workrooms under a single native Mission. A user does not need to switch applications to complete the outcome. Workroom definitions reference shared resources; removal of a view does not delete shared data or Agents. Cross-Workroom access never bypasses live authorization.

[Workrooms architecture and terminology](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/WORKROOMS.md) · [Master roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/ROADMAP.md)

## Centralized governance and access management

<img src="docs/assets/oss-policy-control-plane.svg" alt="Planned centralized policy administration with distributed enforcement in Agentic Company and external gateways" width="100%">

**Planned governance direction:** one native authority model, centrally managed policy and access lifecycle, and optional external policy decisions. The Core always enforces its own live scope, grants, budget, approvals and evidence requirements. An external allow cannot override a native deny.

The proposed Policy Control Plane is a candidate separately deployable companion, not a required service. It would manage versioned policies, access requests and reviews, simulations, distribution and audit, with typed enforcement adapters for Agentic Company and external gateways. OPA, Cerbos, Cedar, OpenFGA, Keycloak and AuthZEN are evaluation targets, not claims of supported integrations. Initial work reuses existing native controls and evaluates existing engines; independent product extraction requires demonstrated reuse.

[Governance architecture and GOV workstream](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md)

## EA Agentic Platform — ecosystem direction

Agentic Company is the active alpha within a planned modular ecosystem. Security Fabric and AI Gateway are independent product concepts; Context Engine and Model Engine are future candidates. The original application repository was transferred into [EA-Agentic/company](https://github.com/EA-Agentic/company), retaining its original repository ID and history. The [historical bootstrap](https://github.com/EA-Agentic/company-bootstrap) is not a second application. The goal is shared versioned integration contracts, not mandatory deployment of the whole suite. Existing native Memory, Governance and work authority remain intact. See the [ecosystem and separation roadmap](docs/plan/ecosystem/README.md).

## Model providers and interoperability

The platform is designed to avoid dependence on a single model vendor. Optional model connections use operator-controlled endpoints and credentials, declared limits/pricing and reviewed spending. The keyless sample needs no model account.

We welcome collaboration on provider integrations, reproducible agent benchmarks, token efficiency, context management, and standards-based interoperability. A provider-specific integration or performance claim requires actual validation; no vendor sponsorship or partnership is asserted.

- [Configure a model](docs/MODEL_CONNECTIONS.md)
- [MCP catalog](docs/MCP_CATALOG.md)
- [Protocol roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/INTEROPERABILITY.md)

## Quickstart

Prerequisites: Linux x86-64, Git, Docker Engine with Compose 2.24+, Python 3.12+ and Make.

```bash
git clone https://github.com/EA-Agentic/company.git
cd company
git switch develop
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

Use `make local-down` to stop the services while retaining data. For the active candidate, use the [develop branch](https://github.com/EA-Agentic/company/tree/develop) and its matching instructions. Do not deploy the alpha as a production service without qualification.

[Deployment and troubleshooting](docs/DEPLOYMENT.md) · [First workspace](docs/WORKSPACE.md) · [Model setup](docs/MODEL_CONNECTIONS.md)

## Roadmap

The original 171-card M0–M9 program covers Foundation, Workspace UX, Verified Execution, Team & Identity, Automation, Workspace GitOps, Protocols & Ecosystem, Evaluation & Memory, Production Readiness and Release & Adoption.

<img src="docs/assets/program-roadmap.svg" alt="Original M0–M9 program roadmap" width="100%">

The [master development program](https://github.com/EA-Agentic/company/tree/develop/docs/plan/master) (recorded 2026-12-14) coordinates the next stages:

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
| P09 | Modular Application Platform, Capability Registry & SDK |
| P10 | Workroom Builder & Composition Engine |
| P11 | Reusable Modules, Workroom Templates & Solutions |

P09–P11 labels reflect the [Workrooms direction](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/WORKROOMS.md). Existing package IDs and evidence remain intact; exact implementation contracts must be reconciled before activation. P00 readiness is the boundary for dependent expansion. The supplemental [Native Memory program](https://github.com/EA-Agentic/company/tree/develop/docs/plan/memory) contains 80 development cards and 14 gates; the [Product Design program](https://github.com/EA-Agentic/company/tree/develop/docs/design/next) contains 64 development cards and 12 gates. Nine additional expansion phases contain 55 high-level work packages. These overlapping plans must not be added into one completion percentage.

**Track progress:** [canonical roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/PROGRAM_ROADMAP.md) · [master roadmap](https://github.com/EA-Agentic/company/tree/develop/docs/plan/master/ROADMAP.md) · [development closure matrix](https://github.com/EA-Agentic/company/blob/develop/docs/plan/FINAL_DEVELOPMENT_COMPLETION_REPORT.md). Source-start coverage, independent acceptance and release readiness are distinct.

## Ecosystem

[EA Agentic Platform](https://github.com/EA-Agentic/platform) coordinates the companion products and their integration contracts. The [organization overview](https://github.com/EA-Agentic) shows which products are concepts and where the Company source lives. The [repository transfer record](docs/plan/ecosystem/INTEGRATION_RECORD.md) records the verified source migration and the preserved bootstrap.

See the [provider-neutral readiness dossier](docs/plan/funding/READINESS.md) for project preparation, public evidence and contribution plans. No provider is selected for submission.

## Documentation

| Topic | Guide |
| --- | --- |
| Getting started | [Deployment](docs/DEPLOYMENT.md), [Workspace](docs/WORKSPACE.md) |
| Models and tools | [Model connections](docs/MODEL_CONNECTIONS.md), [MCP catalog](docs/MCP_CATALOG.md), [scoped MCP read](docs/MCP_READ_OPERATION.md) |
| Architecture | [Architecture](docs/ARCHITECTURE.md), [Workrooms direction](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/WORKROOMS.md), [prior master architecture](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/ARCHITECTURE.md) |
| Operations and security | [Operations](docs/OPERATIONS.md), [Security](SECURITY.md), [Public readiness](docs/PUBLIC_READINESS.md) |
| Development | [Repository guide](AGENTS.md), [Roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/PROGRAM_ROADMAP.md), [Changelog](CHANGELOG.md), [Releasing](docs/RELEASING.md) |
| Public presentation | [Brand & OSS program](https://github.com/EA-Agentic/company/blob/develop/docs/branding/README.md), [architecture atlas](docs/plan/ecosystem/branding/ATLAS.md), [public positioning](docs/plan/ecosystem/branding/POSITIONING.md) |
| Historical status | [README archive](docs/plan/README_HISTORY_DEVELOP_20261214.md) |

## Contributing & collaboration

Agentic Company is an open-source project in active development. Contributions are welcome, especially reproducible bug reports, documentation, provider compatibility, MCP interoperability, evaluation fixtures, accessibility and self-hosted deployment feedback.

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md), then discuss a scoped change in [GitHub Issues](https://github.com/EA-Agentic/company/issues). Keep actual evidence separate from plans. Do not publish credentials or private deployment information.

We are interested in collaborations with model providers, open-source infrastructure teams, research communities and early adopters who want to build reliable, governable agentic systems. Support in model access, infrastructure, testing and technical feedback can help advance the public roadmap. No partnership or funding is claimed.

## Project presentation and evidence

The public presentation evolves alongside the product. See the [brand and OSS presentation program](https://github.com/EA-Agentic/company/blob/develop/docs/branding/README.md) for source-linked research, the [product positioning and claims register](docs/plan/ecosystem/branding/POSITIONING.md), the [architecture atlas](docs/plan/ecosystem/branding/ATLAS.md), [proposed visual family](docs/plan/ecosystem/branding/IDENTITY.md) and separately gated media review. The current screenshot is historical; all new Workroom graphics are explicitly target concepts. No partnership, release or production readiness is claimed.

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE).

---

<p align="center"><strong>Build. Run. Govern. Evolve.</strong></p>
