"""Rehearse 0148 upgrade and enforce its scoped material-function grants."""

import os

from alembic import command
import pytest
from sqlalchemy import create_engine, inspect, text

from agentic_company.migration_check import verify_schema
from test_native_continuation_migration import seed_root
from test_native_gate_migrations import migration_database  # noqa: F401


PRIOR = "0147_parent_document_consult"
REVISION = "0148_native_dependency_inputs"
TABLE = "mission_task_native_admissions"

INTERNAL = "public.agentic_company_synthesis_inputs(text,text,boolean)"
MATERIAL = "public.agentic_company_synthesis_material(text,text)"


def test_synthesis_upgrade_preserves_admissions_and_refuses_to_discard_pins(migration_database):
    cfg, engine = migration_database
    command.upgrade(cfg, PRIOR)
    with engine.begin() as conn:
        receipt = seed_root(conn)
    assert "dependency_inputs_json" not in {col["name"] for col in inspect(engine).get_columns(TABLE)}
    command.upgrade(cfg, REVISION)
    record = text("""
        SELECT workspace_id, dependency_inputs_json FROM mission_task_native_admissions
        WHERE run_id = :run
    """)
    with engine.connect() as conn:
        assert tuple(conn.execute(record, {"run": receipt["root_run_id"]}).one()) == (receipt["workspace_id"], None)
    command.downgrade(cfg, PRIOR)
    assert "dependency_inputs_json" not in {col["name"] for col in inspect(engine).get_columns(TABLE)}
    command.upgrade(cfg, "head")
    verify_schema(engine)
    command.downgrade(cfg, REVISION)

    # Representative retained bytes are sufficient to exercise the history guard.
    retained = '[{"producer_task_id":"fixture"}]'
    with engine.begin() as conn:
        conn.execute(text("""
            UPDATE mission_task_native_admissions SET dependency_inputs_json = :pins WHERE run_id = :run
        """), {"pins": retained, "run": receipt["root_run_id"]})

    with pytest.raises(RuntimeError, match="Cannot remove retained synthesis admission proofs"):
        command.downgrade(cfg, PRIOR)
    with engine.connect() as conn:
        assert tuple(conn.execute(record, {"run": receipt["root_run_id"]}).one()) == (receipt["workspace_id"], retained)
        assert conn.scalar(text("SELECT version_num FROM alembic_version")) == REVISION


@pytest.mark.skipif(
    not all(os.getenv(f"AGENTIC_COMPANY_TEST_DB_{role}_URL") for role in ("API", "MODEL", "ADVISORY", "INTERACTIONS")),
    reason="Disposable restricted PostgreSQL logins are required",
)
@pytest.mark.parametrize(("role", "can_read_material"), [
    ("API", True), ("MODEL", True), ("ADVISORY", False), ("INTERACTIONS", False),
])
def test_current_synthesis_functions_expose_only_the_bounded_material_reader(role, can_read_material):
    engine = create_engine(os.environ[f"AGENTIC_COMPANY_TEST_DB_{role}_URL"])
    permission = text("SELECT has_function_privilege(current_user, :signature, 'EXECUTE')")
    try:
        with engine.connect() as conn:
            assert conn.scalar(permission, {"signature": INTERNAL}) is False
            assert conn.scalar(permission, {"signature": MATERIAL}) is can_read_material
    finally:
        engine.dispose()
