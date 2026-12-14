"""Preserve existing native admissions across document-proof upgrades."""

import json

import pytest
from alembic import command
from sqlalchemy import inspect, text

from test_native_continuation_migration import seed_root
from test_native_gate_migrations import migration_database  # noqa: F401


def test_legacy_admission_and_document_proof_survive_guarded_downgrade(migration_database):
    cfg, engine = migration_database
    parent = "0145_native_task_source_fence"
    revision = "0146_native_document_proofs"
    table = "mission_task_native_admissions"
    command.upgrade(cfg, parent)
    with engine.begin() as conn:
        receipt = seed_root(conn)
    command.upgrade(cfg, revision)
    root = {"rid": receipt["root_run_id"]}
    query = text("SELECT origin_pins_json FROM mission_task_native_admissions WHERE run_id=:rid")
    with engine.connect() as conn:
        assert conn.execute(query, root).one() == (None,)
    command.downgrade(cfg, parent)
    assert "origin_pins_json" not in {col["name"] for col in inspect(engine).get_columns(table)}
    command.upgrade(cfg, revision)
    pins = json.dumps({receipt["run_id"]: "a" * 64})
    with engine.begin() as conn:
        conn.execute(
            text("UPDATE mission_task_native_admissions SET origin_pins_json=:pins WHERE run_id=:rid"),
            {**root, "pins": pins},
        )
    with pytest.raises(RuntimeError, match="Refusing to discard recorded native document input proofs"):
        command.downgrade(cfg, parent)
    with engine.connect() as conn:
        assert conn.execute(query, root).one() == (pins,)
