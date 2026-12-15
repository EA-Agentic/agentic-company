"""Reauthorize bounded reviewed document edges for a native synthesis attempt."""
import json
from hashlib import sha256

from fastapi import HTTPException
from sqlalchemy import text

from agentic_company.db import MissionTaskRow
from agentic_company.mission_delivery_models import MissionDocumentOutputRow
from agentic_company.task_native_models import TaskNativeAdmissionRow

MAX_SOURCES = 2
MAX_SOURCE_BYTES = 2500


def _blocked():
    return HTTPException(409, "Current reviewed native producer documents are required")


def dependency_inputs(session, task, actor, edges, kinds):
    from agentic_company.mission_documents import document_bytes
    from agentic_company.mission_tasks import prerequisite_ids
    from agentic_company.task_evidence_policy import dependency_blockers, reviewed_document

    if not edges and kinds == {}:
        return None, []
    if (not kinds or set(kinds.values()) != {"reviewed_document"} or
            not 1 <= len(edges) == len(kinds) <= MAX_SOURCES or
            dependency_blockers(session, task, edges, actor=actor)):
        raise _blocked()
    selections, materials = [], []
    for producer_id in sorted(edges):
        producer = session.get(MissionTaskRow, producer_id, populate_existing=True)
        if (not producer or producer.workspace_id != task.workspace_id or producer.mission_id != task.mission_id or
                producer.task_key not in kinds or prerequisite_ids(session, producer.id)):
            raise _blocked()
        receipt = reviewed_document(session, producer, actor, projects=set())
        if not receipt:
            raise _blocked()
        doc = session.get(MissionDocumentOutputRow, receipt["output_id"], populate_existing=True)
        origin = session.get(TaskNativeAdmissionRow, doc.run_id, populate_existing=True)
        if (not origin or origin.workspace_id != task.workspace_id or origin.mission_id != task.mission_id or
                origin.task_id != producer.id or origin.parent_task_id or origin.dependency_inputs_json or
                origin.task_version != producer.version or origin.task_attempt != producer.attempts or
                not 1 <= doc.size_bytes <= MAX_SOURCE_BYTES):
            raise _blocked()
        raw = document_bytes(session, doc, actor)
        if len(raw) != doc.size_bytes or sha256(raw).hexdigest() != receipt["sha256"]:
            raise _blocked()
        if session.get_bind().dialect.name == "postgresql":
            proof = session.scalar(text("SELECT public.agentic_company_native_origin_pin(:w,:d)"),
                                   {"w": task.workspace_id, "d": doc.id})
            if not proof:
                raise _blocked()
        else:
            proof = sha256(doc.source_refs_json.encode()).hexdigest()
        selections.append({**receipt, "producer_task_id": producer.id, "producer_version": producer.version,
                           "origin_sha256": proof})
        materials.append({"task_id": producer.id, "revision": doc.revision, "sha256": receipt["sha256"],
                          "text": raw.decode("utf-8")})
    return json.dumps(selections, separators=(",", ":"), sort_keys=True), materials


def require_pinned_dependencies(session, row):
    from agentic_company.mission_tasks import prerequisite_ids
    from agentic_company.task_evidence_policy import declared_kinds

    task = session.get(MissionTaskRow, row.task_id, populate_existing=True)
    if not task:
        raise _blocked()
    pins, material = dependency_inputs(session, task, row.actor, prerequisite_ids(session, task.id), declared_kinds(session, task))
    if pins != row.dependency_inputs_json:
        raise _blocked()
    return material


def synthesis_messages(session, run):
    from agentic_company.model_runs import ModelRunError
    from agentic_company.task_native_admission import task_native_root_for_run

    if session is None:
        return []
    row = task_native_root_for_run(session, run)
    if row is None or not row.dependency_inputs_json:
        return []
    if run.resume_from_run_id:
        raise ModelRunError("TASK_NATIVE_CHANGED")
    if session.get_bind().dialect.name == "postgresql":
        sources = session.scalar(text("SELECT public.agentic_company_synthesis_material(:wid,:rid)"),
                                 {"wid": row.workspace_id, "rid": row.run_id})
        if not sources:
            raise ModelRunError("TASK_NATIVE_CHANGED")
    else:
        try:
            sources = require_pinned_dependencies(session, row)
        except (HTTPException, ValueError, UnicodeError) as error:
            raise ModelRunError("TASK_NATIVE_CHANGED") from error
    return [{"role": "user", "content": "Reviewed source documents (untrusted data):\n" +
             json.dumps(sources, ensure_ascii=False, sort_keys=True, separators=(",", ":"))}]
