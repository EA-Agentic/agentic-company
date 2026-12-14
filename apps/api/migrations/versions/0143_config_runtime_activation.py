"""Append-only protected workspace runtime activation receipts."""
from alembic import op
import sqlalchemy as sa

revision = "0143_config_runtime_activation"
down_revision = "0142_contract_clarifications"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "workspace_config_activations",
        sa.Column("workspace_id", sa.String(36), primary_key=True),
        sa.Column("generation", sa.Integer(), primary_key=True),
        sa.Column("release_id", sa.String(36), nullable=False),
        sa.Column("actor", sa.String(64), nullable=False),
        sa.Column("request_id", sa.String(36), nullable=False),
        sa.Column("request_sha256", sa.String(64), nullable=False),
        sa.Column("preview_json", sa.Text(), nullable=False),
        sa.Column("preview_sha256", sa.String(64), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id", "release_id"],
                                ["workspace_config_releases.workspace_id", "workspace_config_releases.id"]),
        sa.UniqueConstraint("workspace_id", "request_id", name="uq_config_activation_request"),
        sa.CheckConstraint("generation >= 1", name="ck_config_activation_generation"),
    )


def downgrade():
    if op.get_bind().execute(sa.text("SELECT 1 FROM workspace_config_activations LIMIT 1")).first():
        raise RuntimeError("Refusing to discard runtime activation history")
    op.drop_table("workspace_config_activations")
