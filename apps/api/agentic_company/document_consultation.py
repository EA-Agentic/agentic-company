"""Bind one explicitly selected shared document to its existing parent consultation."""

import json
from hashlib import sha256

from fastapi import HTTPException
from sqlalchemy import or_, select, text

from agentic_company.db import (
    CollaborationRequestRow,
    ConversationMessageRow,
    ConversationTurnRow,
    MissionTaskRow,
    TaskInteractionRow,
)
from agentic_company.mission_delivery_models import (
    MissionDocumentOutputRow,
    ParentDocumentConsultationRow,
    TaskDocumentReturnRow,
)
from agentic_company.project_scope import ProjectScopeError
from agentic_company.task_document_returns import _verified


def _postgres(session):
    return session.get_bind().dialect.name == "postgresql"


def _checked(session, link, actor):
    checked = _verified(session, link, actor)
    if not checked:
        return None
    receipt, envelope = checked
    from agentic_company.mission_documents import document_bytes

    output = session.get(MissionDocumentOutputRow, receipt.output_id)
    original = session.get(CollaborationRequestRow, link.collaboration_id)
    turn = session.get(ConversationTurnRow, output.turn_id)
    message = session.get(ConversationMessageRow, turn.message_id) if turn else None
    if not original or original.hops != 1 or not message or message.sequence != 1:
        return None
    task_ids = (receipt.parent_task_id, receipt.child_task_id)
    another_delegation = session.scalar(
        select(TaskInteractionRow.collaboration_id)
        .join(
            CollaborationRequestRow,
            CollaborationRequestRow.id == TaskInteractionRow.collaboration_id,
        )
        .where(
            TaskInteractionRow.workspace_id == receipt.workspace_id,
            TaskInteractionRow.collaboration_id != link.collaboration_id,
            CollaborationRequestRow.kind == "delegate",
            or_(
                TaskInteractionRow.task_id.in_(task_ids),
                TaskInteractionRow.child_task_id.in_(task_ids),
            ),
        )
        .limit(1)
    )
    if another_delegation:
        return None
    source = json.loads(output.source_refs_json)
    initial = source["initial"]
    calls = source["calls"]
    if (
        envelope["project_ids"]
        or output.size_bytes > 2500
        or initial["state"] != "current"
        or [item["kind"] for item in initial["items"]] != ["history"]
        or len(calls) != 1
        or calls[0].get("tool_count") != 0
        or any(
            calls[0].get(key)
            for key in (
                "reference_preview_sha256",
                "prompt_skills_sha256",
                "attachment_manifest_sha256",
                "resume_from_run_id",
            )
        )
    ):
        return None
    content = document_bytes(session, output, actor).decode("utf-8")
    if not content or "\x00" in content:
        return None
    return receipt, {
        "child_task_id": receipt.child_task_id,
        "receipt_sha256": receipt.receipt_sha256,
        "answer": content,
    }


def _local_pin(session, link, receipt, actor):
    from agentic_company.security_models import WorkspaceMemberRow

    parent = session.get(MissionTaskRow, receipt.parent_task_id, populate_existing=True)
    role = "local-operator"
    if actor != "local-operator":
        member = session.get(
            WorkspaceMemberRow, (receipt.workspace_id, actor), populate_existing=True
        )
        if not member or member.role not in {"editor", "reviewer", "admin"}:
            return None
        role = member.role
    fields = [
        receipt.receipt_sha256,
        link.collaboration_id,
        actor,
        role,
        parent.version,
        parent.owner_agent_id,
    ]
    return sha256(json.dumps(fields, separators=(",", ":")).encode()).hexdigest()


def bind_document_consultation(session, request, link, actor, expected):
    try:
        checked = _checked(session, link, actor)
    except (HTTPException, ProjectScopeError, ValueError, KeyError, TypeError) as error:
        raise HTTPException(409, "Document source is no longer available") from error
    if (
        not checked
        or checked[0].receipt_sha256 != expected
        or request.to_agent_id
        != session.get(CollaborationRequestRow, link.collaboration_id).to_agent_id
    ):
        raise HTTPException(409, "Exact shared document and original accepted recipient required")
    receipt, _ = checked
    seal = _local_pin(session, link, receipt, actor)
    if _postgres(session):
        session.flush()
        seal = session.scalar(
            text("SELECT public.agentic_company_parent_doc_proof(:w,:c,:r,:a)"),
            {"w": link.workspace_id, "c": request.id, "r": receipt.id, "a": actor},
        )
        if not seal:
            raise HTTPException(409, "Document does not meet the parent consultation profile")
    if not seal:
        raise HTTPException(409, "Document selector no longer has current authority")
    session.add(
        ParentDocumentConsultationRow(
            collaboration_id=request.id, return_id=receipt.id, actor=actor, authority_sha256=seal
        )
    )


def current_document_context(session, request):
    if _postgres(session):
        result = session.scalar(
            text("SELECT public.agentic_company_parent_doc_context(:w,:c)"),
            {"w": request.workspace_id, "c": request.id},
        )
        if result == {}:
            raise ValueError("DELEGATED_RETURN_INVALID")
        return result
    pin = session.get(ParentDocumentConsultationRow, request.id)
    if pin is None:
        return None
    receipt = session.get(TaskDocumentReturnRow, pin.return_id)
    link = session.get(TaskInteractionRow, receipt.collaboration_id) if receipt else None
    if not link or link.workspace_id != request.workspace_id:
        raise ValueError("DELEGATED_RETURN_INVALID")
    try:
        checked = _checked(session, link, pin.actor)
    except (HTTPException, ProjectScopeError, KeyError, TypeError, ValueError) as error:
        raise ValueError("DELEGATED_RETURN_INVALID") from error
    original_request = session.get(CollaborationRequestRow, link.collaboration_id)
    if (
        not checked
        or checked[0].id != pin.return_id
        or _local_pin(session, link, checked[0], pin.actor) != pin.authority_sha256
        or not original_request
        or request.to_agent_id != original_request.to_agent_id
    ):
        raise ValueError("DELEGATED_RETURN_INVALID")
    return checked[1]


def document_handoff_current(session, wid, cid):
    if _postgres(session):
        return (
            session.scalar(
                text("SELECT public.agentic_company_parent_doc_current(:w,:c)"),
                {"w": wid, "c": cid},
            )
            is True
        )
    pin = session.get(ParentDocumentConsultationRow, cid)
    if pin is None:
        return True
    request = session.get(CollaborationRequestRow, cid)
    try:
        return bool(
            request and request.workspace_id == wid and current_document_context(session, request)
        )
    except (ValueError, HTTPException):
        return False
