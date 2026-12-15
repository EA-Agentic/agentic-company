# Architecture decision register

Recorded 2026-12-14. This register extends the [existing decisions](../DECISIONS.md) and [ECO plan](../master/ECOSYSTEM.md); no previously accepted evidence is overwritten. "Owner direction" records the explicit scope; "Proposed" requires further review before runtime implementation.

| ID | Status | Decision / rationale | Consequence and reconsideration |
|---|---|---|---|
| ECO-ADR-01 | Owner direction | EA Agentic brand; EA Agentic Platform umbrella; five independent products | Platform coordinates only; verify legal/name clearance separately |
| ECO-ADR-02 | Owner direction | Canonical original repository remains source of truth; Company namespace is pointer only | Preserve full history; transfer only with explicit approval and migration gate |
| ECO-ADR-03 | Owner direction | Model Engine replaces working name ModelOps; gateway is actual repo name | Keep historical docs and clarify new canonical names; no schema rename |
| ECO-ADR-04 | Owner direction | Security Fabric includes Policy Control Plane but is broader | Native enforcement is not delegated to AI or external allow |
| ECO-ADR-05 | Owner direction | Preserve native Memory and conditional extraction | Avoid duplicate storage/authority; require proven independent consumer and migration |
| ECO-ADR-06 | Owner direction | Reuse gateway, security, and model engines | Compare exact versions/rights; build only measured gaps |
| ECO-ADR-07 | Owner direction | CloudOps, DataOps, DevOps, SecOps and AgentOps remain experiences | No new independent product by default; reconcile Workrooms direction |
| ECO-ADR-08 | Proposed | Versioned APIs/events/identity/telemetry/GitOps contracts and optional adapters | Freeze per packet; no mandatory full suite or shared writable DB |
| ECO-ADR-09 | Proposed | Local authority plus required external decision, deterministic PEPs, no weaker automatic fallback | Conformance, outage and revocation evidence required |
| ECO-ADR-10 | Proposed | Independent deployment, migration, single writer, rollback and supported version matrix | No extraction until objective gates pass |
| ECO-ADR-11 | Proposed | Interim family visual language, target-labelled diagrams and claims rules | Preserve Company branding; owner approval and rendered QA pending |
| ECO-ADR-12 | Proposed | New repository source licensing, public contribution policy and distribution | Review licenses before source publication; no assumed legal clearance or partnership |

Any new or disputed decision is proposed until reviewed. Reference the exact commit, affected contracts, alternatives and acceptance/rollback consequences in a future ADR. No new runtime work is activated.

## Repository ownership execution

ECO-ADR-02 preserved the personal repository pending a separately approved transfer. The owner subsequently approved the native GitHub transfer. The application now resides at `EA-Agentic/company` with its original repository ID, Git history, Issues and PRs. The bootstrap remains separately preserved. See [Integration Record](INTEGRATION_RECORD.md).
