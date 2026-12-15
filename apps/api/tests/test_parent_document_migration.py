"""Preserve existing data and the earlier PostgreSQL claim function on downgrade."""

from alembic import command
from sqlalchemy import inspect, text

from test_model_connections import master_key  # noqa: F401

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


def test_migration_with_a_retained_parent_receipt_refuses_downgrade(migration_database, master_key, tmp_path):
    import pytest
    from agentic_company.oidc import SecuritySettings
    from test_mission_tasks import close, setup
    from test_parent_document_consultations import admit_consultation
    from test_task_document_returns import prepare_delegation, worker_sessions

    cfg, engine = migration_database
    current = "0147_parent_document_consult"
    # The API fixture uses the current ORM. Preserve the 0147 receipt on a
    # supported downgrade before running the targeted older guard.
    command.upgrade(cfg, "head")
    url = engine.url.render_as_string(hide_password=False)
    api, app_engine, factory, wid, _, tasks, org = setup(tmp_path, database_url=url)
    try:
        with worker_sessions(url, None) as (interactions, models):
            flow = prepare_delegation(api, api, factory, wid, tasks, org, interactions, models, SecuritySettings())
            _, cid, _ = admit_consultation(flow, check_replay=False)
    finally:
        close(api, app_engine)
    command.downgrade(cfg, current)
    assert "dependency_inputs_json" not in {
        column["name"] for column in inspect(engine).get_columns("mission_task_native_admissions")
    }
    with pytest.raises(RuntimeError, match="consultation receipts exist"):
        command.downgrade(cfg, "0146_native_document_proofs")
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT collaboration_id FROM parent_document_consultations")) == cid
        assert conn.scalar(text("SELECT version_num FROM alembic_version")) == current
