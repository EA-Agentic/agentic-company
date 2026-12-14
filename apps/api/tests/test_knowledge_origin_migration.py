"""Existing imported revisions retain their stored bytes throughout a 0144 round trip."""
from hashlib import sha256
from uuid import uuid4

from alembic import command
from sqlalchemy import inspect, select, text

from agentic_company.schema_metadata import metadata
from test_native_continuation_migration import seed_root
from test_native_gate_migrations import migration_database  # noqa: F401


def test_document_membership_view_on_preexisting_imports(migration_database):
    config, engine = migration_database
    parent = "0143_config_runtime_activation"
    revision = "0144_knowledge_document_origins"
    command.upgrade(config, parent)
    content = b"Preserved bytes."
    digest = sha256(content).hexdigest()
    with engine.begin() as conn:
        receipt = seed_root(conn)
        wid = receipt["workspace_id"]
        admissions = metadata.tables["mission_task_native_admissions"].c
        binding = conn.execute(select(admissions.mission_id, admissions.conversation_id,
                                      admissions.turn_id, admissions.run_id)).mappings().one()

        def insert(table, **values):
            return conn.execute(metadata.tables[table].insert().values(
                workspace_id=wid, request_key=str(uuid4()), **values)).inserted_primary_key[0]

        imported = []
        for is_document in (True, False):
            artifact = insert("managed_artifacts", owner_principal_id="operator", filename="source.md",
                              media_type="text/markdown", visibility="private",
                              size_bytes=len(content), sha256=digest, content=content)
            if is_document:
                insert("mission_document_outputs", mission_id=binding["mission_id"], conversation_id=binding["conversation_id"],
                       turn_id=binding["turn_id"], run_id=binding["run_id"], artifact_id=artifact, revision=1,
                       title="Preserved", filename="source.md", media_type="text/markdown", content_sha256=digest,
                       size_bytes=len(content), source_refs_json="{}", created_by="operator")
            source = insert("knowledge_sources", owner_principal_id="operator", title="Import",
                            format="markdown", visibility="private")
            imported.append(insert("knowledge_revisions", source_id=source, revision=1, content_sha256=digest,
                                   content=content.decode(), artifact_id=artifact, parser_version="fixture"))

    for target in (revision, parent, revision):
        if target == parent:
            command.downgrade(config, target)
        else:
            command.upgrade(config, target)
        with engine.connect() as conn:
            revisions = metadata.tables["knowledge_revisions"]
            assert dict(conn.execute(select(revisions.c.id, revisions.c.content_sha256)).all()) == {
                key: digest for key in imported
            }
            if target == parent:
                assert "knowledge_document_origins" not in inspect(conn).get_view_names()
            else:
                assert conn.execute(text("SELECT workspace_id, revision_id FROM knowledge_document_origins")).all() == [
                    (wid, imported[0])]
