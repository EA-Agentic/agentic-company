"""Record actual private-run admission identity; never invent legacy history."""
import hashlib
import json

from fastapi import HTTPException
from sqlalchemy import select
from agentic_company.agent_revision_codec import canonical_json
from agentic_company.db import AgentProfileRow, SkillRevisionRow
from agentic_company.model_runs import ModelRunError
from agentic_company.resource_history import agent_ref, record_profile_revision, skill_ref
from agentic_company.version_control_models import AgentProfileRevisionRow, NativeRunConfigurationPinRow, WorkspaceConfigActivationRow


def _applied_skills(row, pins):
    """Match only the actual pinned Skill generations affected by this activation."""
    if row is None:
        return None
    from agentic_company.config_runtime_activation import _receipt
    receipt = _receipt(row)
    applied = []
    for step in receipt["preview"]["skills"]:
        changed = step["before"] != step["after"]
        expected = (step["slug"], step["after"]["revision_id"], step["generation"] + int(changed))
        if expected in pins:
            applied.append(step["slug"])
    if applied:
        return {"release_id": row.release_id, "generation": row.generation,
                "manifest_sha256": receipt["preview"]["manifest_sha256"],
                "activation_sha256": row.preview_sha256, "skills": applied}
    return None


def record_admission_pin(session, run, skills):
    try:
        config = json.loads(run.config_snapshot_json)
        agent = session.scalar(select(AgentProfileRow).where(
            AgentProfileRow.workspace_id == run.workspace_id, AgentProfileRow.id == run.agent_id
        ).with_for_update().execution_options(populate_existing=True))
        if not agent or agent.version != config["agent_version"]:
            raise ValueError("Agent changed")
        # Only capture the profile at actual admission, never reconstruct an older Run.
        revision = record_profile_revision(session, agent, actor=None, reason="baseline")
        value = {"schema_version": 1, "workspace_id": run.workspace_id, "run_id": run.id,
                 "agent": agent_ref(revision), "skills": [skill_ref(row) for row, _, _ in skills.revisions],
                 "configuration_sha256": hashlib.sha256(run.config_snapshot_json.encode()).hexdigest(),
                 "skill_pins_sha256": hashlib.sha256((run.prompt_skill_pins_json or "").encode()).hexdigest()}
        if skills.revisions:
            row = session.scalar(select(WorkspaceConfigActivationRow).where(
                WorkspaceConfigActivationRow.workspace_id == run.workspace_id
            ).order_by(WorkspaceConfigActivationRow.generation.desc()).limit(1))
            applied = _applied_skills(row, {(r.slug, r.id, g) for r, _, g in skills.revisions})
            if applied:
                value.update(schema_version=2, runtime_skill_activation=applied)
        raw = canonical_json(value).decode()
        sha = hashlib.sha256(raw.encode()).hexdigest()
        existing = session.get(NativeRunConfigurationPinRow, (run.workspace_id, run.id))
        if existing:
            if existing.content_sha256 != sha or existing.content_json != raw:
                raise ValueError("Admission pin changed")
        else:
            session.add(NativeRunConfigurationPinRow(workspace_id=run.workspace_id, run_id=run.id,
                                                      content_json=raw, content_sha256=sha))
    except (HTTPException, ValueError, KeyError, TypeError, AttributeError):
        raise ModelRunError("CONFIGURATION_ADMISSION_PIN_CHANGED") from None


def inspect_admission_pin(session, run):
    row = session.get(NativeRunConfigurationPinRow, (run.workspace_id, run.id))
    if not row:
        return None
    try:
        value = json.loads(row.content_json)
        fields = {"schema_version", "workspace_id", "run_id", "agent", "skills", "configuration_sha256", "skill_pins_sha256"}
        if isinstance(value, dict) and value.get("schema_version") == 2:
            fields.add("runtime_skill_activation")
        if not isinstance(value, dict) or set(value) != fields or value["schema_version"] not in (1, 2):
            raise ValueError("Pin schema")
        if (hashlib.sha256(row.content_json.encode()).hexdigest() != row.content_sha256
            or canonical_json(value).decode() != row.content_json
            or value["workspace_id"] != run.workspace_id or value["run_id"] != run.id
            or value["configuration_sha256"] != hashlib.sha256(run.config_snapshot_json.encode()).hexdigest()
            or value["skill_pins_sha256"] != hashlib.sha256((run.prompt_skill_pins_json or "").encode()).hexdigest()):
            raise ValueError("Pin integrity")
        agent = session.get(AgentProfileRevisionRow, value["agent"]["revision_id"], populate_existing=True)
        config = json.loads(run.config_snapshot_json)
        if (agent is None or agent.workspace_id != run.workspace_id or agent.agent_id != run.agent_id
                or agent.profile_version != config["agent_version"] or agent_ref(agent) != value["agent"]):
            raise ValueError("Agent revision identity")
        pins = json.loads(run.prompt_skill_pins_json)["revisions"] if run.prompt_skill_pins_json else []
        if not isinstance(value["skills"], list) or not isinstance(pins, list) or len(value["skills"]) != len(pins):
            raise ValueError("Skill revision count")
        if value["schema_version"] == 2:
            identity = value["runtime_skill_activation"]
            activation = session.get(WorkspaceConfigActivationRow, (run.workspace_id, identity["generation"]))
            applied = _applied_skills(activation, {(p["slug"], p["revision_id"], p["generation"]) for p in pins})
            if not applied or applied != identity:
                raise ValueError("Skill activation identity")
        for ref, pin in zip(value["skills"], pins):
            skill = session.get(SkillRevisionRow, pin["revision_id"], populate_existing=True)
            if (skill is None or skill.workspace_id != run.workspace_id or skill.slug != pin["slug"]
                    or skill.version != pin["version"] or skill.content_sha256 != pin["content_sha256"]
                    or skill_ref(skill) != ref):
                raise ValueError("Skill revision identity")
    except (HTTPException, ValueError, TypeError, KeyError, AttributeError):
        raise HTTPException(409, "Run configuration provenance unavailable") from None
    return {"sha256": row.content_sha256, "identity": value}
