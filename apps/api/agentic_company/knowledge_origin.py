"""Reauthorize Knowledge text that inherits a Mission document's source boundary."""
from fastapi import HTTPException
from sqlalchemy import column, select, table, text

from agentic_company.db import KnowledgeRevisionRow

from agentic_company.mission_delivery_models import MissionDocumentOutputRow


def _document_revision_ids(session, workspace_id, ids):
    if not ids:
        return set()
    if session.get_bind().dialect.name == "postgresql":
        # The restricted reader may determine whether a revision needs a
        # document grant without inspecting private document identifiers.
        origins = table("knowledge_document_origins", column("workspace_id"), column("revision_id"))
        query = select(origins.c.revision_id).where(
            origins.c.workspace_id == workspace_id, origins.c.revision_id.in_(ids))
    else:
        query = select(KnowledgeRevisionRow.id).join(MissionDocumentOutputRow, (
            MissionDocumentOutputRow.workspace_id == KnowledgeRevisionRow.workspace_id) & (
            MissionDocumentOutputRow.artifact_id == KnowledgeRevisionRow.artifact_id)).where(
                KnowledgeRevisionRow.workspace_id == workspace_id, KnowledgeRevisionRow.id.in_(ids))
    return set(session.scalars(query))


def require_knowledge_origin(session, revision, actor):
    if (revision.artifact_id is not None and
            _document_revision_ids(session, revision.workspace_id, [revision.id])):
        _require_document(session, revision, actor)


def _require_document(session, revision, actor):
    postgres = session.get_bind().dialect.name == "postgresql"
    if actor is None or (postgres and not session.scalar(text(
            "SELECT has_table_privilege('mission_document_outputs', 'SELECT')"))):
        raise HTTPException(404, "Knowledge origin unavailable")
    # Document inspection may itself require a citation. Bound recursive
    # chains and clean up even when the underlying authorization fails.
    from agentic_company.managed_artifacts import readable_artifact
    active = session.info.setdefault("knowledge_origin_checks", set())
    key = (revision.workspace_id, revision.id)
    if key in active or len(active) >= 8:
        raise HTTPException(404, "Knowledge origin unavailable")
    active.add(key)
    try:
        readable_artifact(session, revision.workspace_id, revision.artifact_id, actor)
    finally:
        active.remove(key)
        if not active:
            session.info.pop("knowledge_origin_checks", None)


def hidden_document_revisions(session, workspace_id, rows, actor):
    """Classify a bounded search batch once and check each distinct origin once."""
    revisions = {rev.id: rev for _, rev, _ in rows if rev.artifact_id is not None}
    hidden = set()
    for key in _document_revision_ids(session, workspace_id, tuple(revisions)):
        try:
            _require_document(session, revisions[key], actor)
        except HTTPException as error:
            if error.status_code not in (403, 404, 409):
                raise
            hidden.add(key)
    return hidden
