"""Preserve existing data and the earlier PostgreSQL claim function on downgrade."""

from alembic import command
from sqlalchemy import inspect, text

from test_native_gate_migrations import (
    existing_workspace,
    migration_database,
    workspace_preserved,
)  # noqa: F401


def test_parent_document_migration_preserves_existing_workspace(migration_database):
    cfg, engine = migration_database
    prior = "0146_native_document_proofs"
    current = "0147_parent_document_consult"
    command.upgrade(cfg, prior)
    existing_workspace(engine)
    command.upgrade(cfg, current)
    workspace_preserved(engine)
    table = "parent_document_consultations"
    keys = {
        tuple(fk["constrained_columns"]): fk["referred_table"]
        for fk in inspect(engine).get_foreign_keys(table)
    }
    assert keys == {
        ("collaboration_id",): "mission_task_consultations",
        ("return_id",): "mission_task_document_returns",
    }
    command.downgrade(cfg, prior)
    assert not inspect(engine).has_table(table)
    workspace_preserved(engine)
    if engine.dialect.name == "postgresql":
        with engine.connect() as conn:
            signature = "text,text,text,text,text,integer,integer"
            assert conn.scalar(
                text("SELECT to_regprocedure(:s)"),
                {"s": f"public.agentic_company_claim_advisory_model({signature})"},
            )
            assert (
                conn.scalar(
                    text("SELECT to_regprocedure(:s)"),
                    {"s": f"public.agentic_company_claim_advisory_without_document({signature})"},
                )
                is None
            )
    command.upgrade(cfg, current)
    assert inspect(engine).has_table(table)
