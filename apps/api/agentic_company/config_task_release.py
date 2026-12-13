"""Explicit matching of a reviewed validation release to a live native Task.

A channel selection is not deployment or runtime activation. Require matching
live Agent and active Skill dependencies before normal authorized admission.
"""
from __future__ import annotations

import hashlib
import json

from fastapi import HTTPException

from agentic_company.config_repository import digest
from agentic_company.db import ActiveSkillRow, AgentProfileRow, ConversationMessageRow, ConversationTurnRow, SkillRevisionRow
from agentic_company.resource_history import _snapshot, skill_ref
from agentic_company.version_control_models import WorkspaceConfigChannelEventRow


_FIELDS = {
    "schema_version", "workspace_id", "channel", "channel_generation", "channel_event_id",
    "release_id", "manifest_sha256", "commit_id", "commit_sha256", "tag",
    "agent_revision", "skill_dependency_sha256",
}


def release_from_prompt(prompt: str) -> dict | None:
    try:
        packet = json.loads(prompt.split("\n", 1)[1])
        if not isinstance(packet, dict):
            raise ValueError()
        value = packet.get("configuration_release")
        if value is not None and (
                not isinstance(value, dict) or set(value) != _FIELDS or
                type(value["schema_version"]) is not int or value["schema_version"] != 1 or
                value["channel"] not in {"sandbox", "staging"} or
                type(value["channel_generation"]) is not int or value["channel_generation"] < 1):
            raise ValueError()
        return value
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, UnicodeError):
        raise HTTPException(409, "Task release provenance unavailable") from None


def task_root_release(session, root) -> dict | None:
    """Read the exact immutable admitted prompt; never infer a channel later."""
    turn = session.get(ConversationTurnRow, root.turn_id, populate_existing=True)
    message = session.get(ConversationMessageRow, turn.message_id, populate_existing=True) if turn else None
    if (not turn or turn.workspace_id != root.workspace_id or turn.conversation_id != root.conversation_id or
            not message or message.workspace_id != root.workspace_id or message.conversation_id != root.conversation_id or
            message.author_principal_id != root.actor or message.sequence != 1 or message.attachments_json):
        raise HTTPException(409, "Task release provenance unavailable")
    try:
        if hashlib.sha256(message.content.encode("utf-8")).hexdigest() != root.prompt_sha256:
            raise ValueError()
    except (ValueError, TypeError, AttributeError, UnicodeError):
        raise HTTPException(409, "Task release provenance unavailable") from None
    value = release_from_prompt(message.content)
    if value is not None and (
            value["workspace_id"] != root.workspace_id or
            not isinstance(value["agent_revision"], dict) or
            value["agent_revision"].get("resource_id") != root.agent_id):
        raise HTTPException(409, "Task release scope changed")
    return value


def require_task_release(session, security, wid, agent_id, skills, *, selection=None, inherited=None):
    """Match a new current selection or an exact prior Task binding.

    Runs under the API's existing Workspace write fence. No model or tool
    is called, no channel is changed, and no budget is reserved here.
    """
    from agentic_company.config_releases import _current_channel, _release

    if selection is not None and inherited is not None:
        raise HTTPException(409, "A continuation cannot select a different release")
    if selection is None and inherited is None:
        return None
    if inherited is None:
        event = _current_channel(session, wid, selection.channel)
        release_id, manifest_sha = selection.release_id, selection.manifest_sha256
        if (event is None or event.generation != selection.expected_generation or
                event.release_id != release_id):
            raise HTTPException(409, "Validation channel selection changed; review it again")
    else:
        event = session.get(WorkspaceConfigChannelEventRow, inherited["channel_event_id"], populate_existing=True)
        release_id, manifest_sha = inherited["release_id"], inherited["manifest_sha256"]
        if (event is None or event.workspace_id != wid or event.release_id != release_id or
                event.channel != inherited["channel"] or event.generation != inherited["channel_generation"]):
            raise HTTPException(409, "Original Task release selection unavailable")
    release, manifest = _release(session, wid, release_id, security)
    if (release.manifest_sha256 != manifest_sha or manifest["purpose"] != "validation_candidate" or
            event.workspace_id != wid or event.channel not in {"sandbox", "staging"}):
        raise HTTPException(409, "Exact reviewed validation release required")
    tree = manifest["tree"]
    entries = {item["path"]: item["revision"] for item in tree["entries"]}
    ref = entries.get("agents/" + agent_id + ".json")
    agent = session.get(AgentProfileRow, agent_id, populate_existing=True)
    if (not agent or agent.workspace_id != wid or not agent.enabled or ref is None or
            ref["resource_id"] != agent_id or ref["revision_number"] != agent.version or
            ref["content_sha256"] != _snapshot(agent)[1]):
        raise HTTPException(409, "Current Agent does not match the reviewed release")
    dependencies = [item["skill_revision"] for item in tree["dependency_lock"] if item["agent_id"] == agent_id]
    locked = {item["resource_id"]: item for item in dependencies}
    for slug, expected in locked.items():
        pointer = session.get(ActiveSkillRow, (wid, slug), populate_existing=True)
        revision = session.get(SkillRevisionRow, pointer.revision_id, populate_existing=True) if pointer and pointer.revision_id else None
        if (revision is None or revision.workspace_id != wid or revision.slug != slug or
                revision.evaluation_state != "schema_valid" or skill_ref(revision) != expected):
            raise HTTPException(409, "A declared Skill is not active at the reviewed release revision")
    if any(locked.get(row.slug) != skill_ref(row) for row, _, _ in skills.revisions):
        raise HTTPException(409, "Selected prompt Skills differ from the reviewed release")
    identity = {
        "schema_version": 1, "workspace_id": wid, "channel": event.channel,
        "channel_generation": event.generation, "channel_event_id": event.id,
        "release_id": release.id, "manifest_sha256": release.manifest_sha256,
        "commit_id": release.commit_id, "commit_sha256": manifest["commit_sha256"],
        "tag": release.tag, "agent_revision": ref,
        "skill_dependency_sha256": digest(dependencies),
    }
    if inherited is not None and identity != inherited:
        raise HTTPException(409, "Original Task release identity changed")
    return identity


def require_recorded_release_match(session, run, release):
    """Cross-check the actual immutable admission pin before committing work."""
    if release is None:
        return
    from agentic_company.config_run_pins import inspect_admission_pin

    pin = inspect_admission_pin(session, run)
    if not pin or pin["identity"]["agent"] != release["agent_revision"]:
        raise HTTPException(409, "Actual Run admission differs from the reviewed release")
