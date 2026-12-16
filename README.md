<div align="center">

<img src="docs/assets/readme-v3-hero.svg" alt="Agentic Company — build, run and govern" width="100%" />

[![License](https://img.shields.io/badge/license-Apache--2.0-357a70)](LICENSE) [![Status](https://img.shields.io/badge/status-alpha-d9a441)](docs/PUBLIC_READINESS.md) [![Deployment](https://img.shields.io/badge/deployment-self--hosted-357a70)](docs/DEPLOYMENT.md)

[Quickstart](#quickstart) · [Capabilities](#capabilities) · [Architecture](#architecture) · [Roadmap](#roadmap)

</div>

# Organize AI work. Verify the outcome.

**Agentic Company** is a self-hosted, native-first workspace for building and governing AI-powered organizations. Create structured work, assign human and AI specialists, define scope, inspect results and review evidence.

> **Alpha — under active development; not production-ready.** This branch contains the active development candidate. A model response, Task status, approved output and external effect are different facts. Check [current readiness](docs/PUBLIC_READINESS.md) before relying on a capability.

## See the product

<img src="docs/assets/workshop-board.webp" alt="Genuine historical Local workshop sample work board" width="100%" />

*Historical screenshot of the fictional Local workshop, not a current-head acceptance receipt or a planned UI mockup.*

[First workspace](docs/WORKSPACE.md) · [Mobile screenshot](docs/assets/workshop-mobile.webp) · [Sample video](docs/assets/workshop-demo.mp4)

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

## Capabilities

- **Organize work** — Workspaces, Projects, Goals, Tasks, dependencies, Missions and Agent profiles.
- **Delegate and inspect** — Configured model-backed replies, consultations, scoped native execution and Run inspection.
- **Keep context traceable** — Versioned knowledge and Skills, scoped retrieval and provenance; broader Memory remains planned.
- **Govern changes** — Native workspace roles, scope, approvals, audit, model profiles and budget/usage records. Experimental OIDC profile; external policy is planned.
- **Connect tools** — Operator-approved MCP catalog discovery, bounded argument-free remote reads and grant-scoped inbound JSON paths in development; broader MCP/A2A/ACP remains staged.
- **Review evidence** — Artifacts, reports and effect-specific review. A completed Task is not proof of accepted delivery.

[Exact capability inventory](docs/FEATURES.md) · [Acceptance records](https://github.com/EA-Agentic/company/tree/develop/docs/acceptance) · [Public readiness](docs/PUBLIC_READINESS.md)

## Architecture

<p align="center"><img src="docs/assets/readme-v3-runtime.svg" alt="Company Local alpha source layout: React/Vite, FastAPI native API, PostgreSQL and separate worker roles" width="540" /></p>


The native application adopts a React/Vite client, FastAPI, PostgreSQL and explicit worker roles. Model endpoints supply inference; authorized tools provide bounded capabilities. External protocols do not become a second executor or authorization system.

<p align="center"><img src="docs/assets/readme-v3-architecture.svg" alt="Bounded alpha source lifecycle: organize work, check native scope, review exact evidence" width="540" /></p>


[Native architecture](docs/ARCHITECTURE.md) · [Execution assurance](https://github.com/EA-Agentic/company/blob/develop/docs/plan/EXECUTION_ASSURANCE.md) · [Full architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md)

## Composable Workrooms

**One Company. One Core. Reusable Workrooms.** Target product direction, not currently implemented Builder or domain modules.

<p align="center"><img src="docs/assets/readme-v3-workrooms.svg" alt="Target Workroom direction: reviewed composition, versioned capabilities, one authoritative native Core" width="540" /></p>


- **Builder and templates:** visual or AI-assisted draft definitions, controlled previews and reviewed publication.
- **Modules and SDK:** versioned domain contracts, authorized components and reusable capabilities.
- **Examples:** WebOps, Creative, CloudOps, DataOps, Engineering, Commerce and a composite Digital Agency — proposed, not deployed.

Installing a module, publishing a Workroom and authorizing execution are distinct. A Workroom never becomes another tenant, executor or permission boundary. Core work and native identities stay authoritative; external policy can only narrow native authority.

[Workrooms direction](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/WORKROOMS.md) · [Illustrated feature and Workroom gallery](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/FEATURE_ILLUSTRATIONS.md) · [Governance and policy architecture](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md)

## Roadmap

<p align="center"><img src="docs/assets/readme-v3-roadmap.svg" alt="Master program roadmap: P00 native Core qualification, P01–P08 capability expansion, P09 platform, P10 Builder and P11 reusable Workrooms" width="540" /></p>


**Plan snapshot: 16 December 2026.** The original 171-card M0–M9 program and master P00–P11 remain separately tracked. P00 readiness gates dependent expansion; P01–P08 may run in parallel where their existing dependencies allow. No calendar release date is committed, and the illustration does not change accepted progress.

[Original program roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/PROGRAM_ROADMAP.md) · [Master phases and dependencies](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/ROADMAP.md) · [Native Memory program](https://github.com/EA-Agentic/company/blob/develop/docs/plan/memory/README.md)

## Ecosystem

Company is the active alpha in a planned provider-independent portfolio. [AI Gateway](https://github.com/EA-Agentic/gateway), [Security Fabric](https://github.com/EA-Agentic/security-fabric), [Context Engine](https://github.com/EA-Agentic/context-engine) and [Model Engine](https://github.com/EA-Agentic/model-engine) are independent product concepts. [EA Agentic Platform](https://github.com/EA-Agentic/platform) coordinates compatibility and documentation, not another executor. [Historical bootstrap](https://github.com/EA-Agentic/company-bootstrap) records the original namespace.

[Organization](https://github.com/EA-Agentic) · [Product boundaries](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/PRODUCT_BOUNDARIES.md) · [Separation roadmap](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/SEPARATION_ROADMAP.md)

## Documentation

- **Start:** [Deployment](docs/DEPLOYMENT.md), [Workspace](docs/WORKSPACE.md), [Public readiness](docs/PUBLIC_READINESS.md)
- **Configure:** [Models](docs/MODEL_CONNECTIONS.md), [MCP catalog](docs/MCP_CATALOG.md), [Scoped MCP read](docs/MCP_READ_OPERATION.md)
- **Operate and secure:** [Operations](docs/OPERATIONS.md), [Security](SECURITY.md), [Governance](https://github.com/EA-Agentic/company/blob/develop/docs/plan/master/GOVERNANCE.md)
- **Develop:** [Repository guide](AGENTS.md), [Changelog](CHANGELOG.md), [Releasing](docs/RELEASING.md)
- **Explore evidence and plans:** [Architecture atlas](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/ATLAS.md), [Positioning](https://github.com/EA-Agentic/company/blob/develop/docs/plan/ecosystem/branding/POSITIONING.md), [Project readiness dossier](https://github.com/EA-Agentic/company/blob/develop/docs/plan/funding/READINESS.md)
- **Earlier detailed overview:** [Previous README snapshot](https://github.com/EA-Agentic/company/blob/451bb4567b1882a1f7cbc7028f487287c6e0c92b/README.md)

## Contributing

Help improve reproducible bug reports, documentation, model/provider compatibility, MCP interoperability, evaluation fixtures, accessibility or self-hosted operation.

[Contribution guide](CONTRIBUTING.md) · [Report an issue](https://github.com/EA-Agentic/company/issues) · [Security policy](SECURITY.md)

We welcome technical feedback and collaboration in AI infrastructure and open-source research. No provider sponsorship, funding, partnership or production readiness is claimed. Keep credentials and private deployment data out of public issues.

## License

[Apache License 2.0](LICENSE) · [NOTICE](NOTICE)

---

<p align="center"><strong>Build. Run. Govern. Evolve.</strong></p>
