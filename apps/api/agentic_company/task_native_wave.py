"""Atomically admit a bounded set of individually confirmed native Task leaves."""
from uuid import UUID

from fastapi import HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, OperationalError

from agentic_company.chat_transcript import ChatTranscriptError
from agentic_company.config_repository import write_actor
from agentic_company.conversation_context import ConversationContextError
from agentic_company.conversation_runs import ConversationRunLinkError
from agentic_company.mission_execution_policy import MAX_ACTIVE_DISPATCHES
from agentic_company.mission_tasks import lock_task_graph
from agentic_company.model_budgets import ModelBudgetError, lock_workspace_budget
from agentic_company.model_runs import ModelRunError
from agentic_company.model_runtime_config import ModelResolutionError
from agentic_company.task_native_admission import TaskNativeConfirm, _admit
from agentic_company.task_native_models import TaskNativeAdmissionRow


class ConfirmedLeaf(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: UUID
    confirmation: TaskNativeConfirm


class NativeWave(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tasks: list[ConfirmedLeaf] = Field(min_length=1, max_length=MAX_ACTIVE_DISPATCHES)

    @model_validator(mode="after")
    def require_independent_confirmations(self):
        if len({item.task_id for item in self.tasks}) != len(self.tasks):
            raise ValueError("Each Task must occur once")
        if len({item.confirmation.request_id for item in self.tasks}) != len(self.tasks):
            raise ValueError("Each Task needs a distinct confirmation")
        for item in self.tasks:
            receipt = item.confirmation
            if (receipt.input_resolution is not None or receipt.resume_from_run_id is not None
                    or receipt.expected_resume_checkpoint_sha256 is not None):
                raise ValueError("Resolve or continue an existing attempt individually")
        return self


def register_native_wave_routes(app, factory):
    @app.post("/api/workspaces/{wid}/missions/{mid}/tasks/native-wave", status_code=202)
    def admit_wave(wid: UUID, mid: UUID, payload: NativeWave, request: Request):
        wid, mid = str(wid), str(mid)
        try:
            with factory.begin() as session:
                if lock_workspace_budget(session, wid) is None:
                    raise HTTPException(409, "Workspace model budget unavailable")
                actor = write_actor(session, request, wid, "edit")
                lock_task_graph(session, mid)
                entries = sorted(payload.tasks, key=lambda item: item.task_id)
                keys = [item.confirmation.request_id for item in entries]
                previous = session.scalar(select(func.count()).select_from(TaskNativeAdmissionRow).where(
                    TaskNativeAdmissionRow.workspace_id == wid, TaskNativeAdmissionRow.request_key.in_(keys)))
                if previous not in (0, len(entries)):
                    raise HTTPException(409, "Submit existing and new Task confirmations separately")
                admissions = [_admit(session, request, wid, mid, str(item.task_id), actor, item.confirmation)
                              for item in entries]
                return {"mode": "native", "replayed": bool(previous), "admissions": admissions}
        except IntegrityError:
            raise HTTPException(409, "Concurrent native Task admission; repeat the exact confirmations") from None
        except OperationalError as error:
            if getattr(error.orig, "sqlite_errorcode", 0) & 255 in {5, 6}:
                raise HTTPException(409, "Mission admission busy; repeat the exact confirmations") from None
            raise
        except (ModelRunError, ModelBudgetError, ModelResolutionError, ChatTranscriptError,
                ConversationContextError, ConversationRunLinkError) as error:
            raise HTTPException(409, getattr(error, "code", "Native Task admission unavailable")) from None
