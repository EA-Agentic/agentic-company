"""Expose document-backed Knowledge revision identities for scoped readers."""
from alembic import op

revision = "0144_knowledge_document_origins"
down_revision = "0143_config_runtime_activation"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""CREATE VIEW knowledge_document_origins AS
        SELECT r.workspace_id, r.id AS revision_id
        FROM knowledge_revisions r
        WHERE EXISTS (
            SELECT 1 FROM mission_document_outputs d
            WHERE d.workspace_id = r.workspace_id AND d.artifact_id = r.artifact_id
        )""")


def downgrade():
    op.execute("DROP VIEW knowledge_document_origins")
