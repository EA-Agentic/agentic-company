"""Upgrade an existing schema and retain runtime activation history on downgrade."""
from uuid import uuid4

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text

from agentic_company.main import create_app
from test_config_runtime_activation import checked, published
from test_native_gate_migrations import existing_workspace, migration_database  # noqa: F401
from test_skills import activate, evaluate, propose


def test_runtime_activation_upgrade_and_retention(migration_database, monkeypatch):
    cfg, engine = migration_database
    parent, target = "0142_contract_clarifications", "0143_config_runtime_activation"
    command.upgrade(cfg, parent)
    existing_workspace(engine)
    command.upgrade(cfg, target)
    assert inspect(engine).has_table("workspace_config_activations")
    command.downgrade(cfg, parent)
    assert not inspect(engine).has_table("workspace_config_activations")
    command.upgrade(cfg, target)
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM workspaces WHERE id='legacy'")) == 1
    monkeypatch.setenv("AGENTIC_COMPANY_DB_BOOTSTRAP", "false")
    with TestClient(create_app(engine.url.render_as_string(hide_password=False))) as client:
        wid = checked(client.post("/api/workspaces", json={"name": "Retention rehearsal", "blueprint_id": "blank"}))["id"]
        root = f"/api/workspaces/{wid}"
        repo, skills = root + "/version-control", root + "/skills"
        checked(client.post(repo + "/initialize", json={"request_id": str(uuid4())}))
        initial = checked(propose(client, skills))
        checked(evaluate(client, skills, initial))
        checked(activate(client, skills, initial))
        release = published(client, repo, wid, "rehearsal", [initial])
        monkeypatch.setenv("AGENTIC_COMPANY_RUNTIME_ACTIVATION_WORKSPACE", wid)
        path = repo + "/releases/" + release["id"]
        preview = checked(client.get(path + "/activation-preview"))
        checked(client.post(path + "/activate", json={"request_id": str(uuid4()),
            "expected_preview_sha256": preview["preview_sha256"], "confirm_workspace_activation": True}))
    with pytest.raises(RuntimeError, match="Refusing to discard runtime activation history"):
        command.downgrade(cfg, parent)
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT preview_sha256 FROM workspace_config_activations WHERE workspace_id=:wid"),
                           {"wid": wid}) == preview["preview_sha256"]
