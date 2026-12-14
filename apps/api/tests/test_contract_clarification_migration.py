"""Preserve existing Mission contracts and refuse to discard review findings."""
from uuid import uuid4

from alembic import command
import pytest
from sqlalchemy import inspect, text

from agentic_company.schema_metadata import metadata
from test_native_gate_migrations import migration_database  # noqa: F401


def test_preexisting_contract_survives_upgrade_and_clarification_is_retained(migration_database):
    config, engine = migration_database
    parent = "0141_task_native_continuations"
    revision = "0142_contract_clarifications"
    command.upgrade(config, parent)
    with engine.begin() as conn:
        workspace = conn.execute(metadata.tables["workspaces"].insert().values(
            name="Migration check", blueprint_id="blank")).inserted_primary_key[0]
        mission = conn.execute(metadata.tables["missions"].insert().values(
            workspace_id=workspace, objective="Check the contract")).inserted_primary_key[0]
        row = conn.execute(metadata.tables["mission_contract_revisions"].insert().values(
            workspace_id=workspace, mission_id=mission, revision=1, original_request="Check the contract",
            request_key=str(uuid4()), source_plan_sha256="a"*64, contract_sha256="b"*64, contract_json="{}",
            state="draft", change_summary="Original contract", created_by="operator")).inserted_primary_key[0]
    command.upgrade(config, revision)
    command.downgrade(config, parent)
    assert "clarification_json" not in {c["name"] for c in inspect(engine).get_columns("mission_contract_revisions")}
    command.upgrade(config, revision)
    with engine.begin() as conn:
        assert conn.execute(text("SELECT state, contract_sha256, clarification_json FROM mission_contract_revisions "
                                 "WHERE id=:id"), {"id": row}).one() == ("draft", "b"*64, None)
        conn.execute(text("UPDATE mission_contract_revisions SET clarification_json=:review WHERE id=:id"),
                     {"review": '{"question":"Confirm the retention policy."}', "id": row})
    with pytest.raises(RuntimeError, match="Refusing to discard contract clarification history"):
        command.downgrade(config, parent)
    with engine.begin() as conn:
        assert conn.scalar(text("SELECT clarification_json FROM mission_contract_revisions WHERE id=:id"),
                           {"id": row}) == '{"question":"Confirm the retention policy."}'
