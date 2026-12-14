"""Preserve reviewer clarification requests on exact Mission contract revisions."""
from alembic import op
import sqlalchemy as sa


revision = "0142_contract_clarifications"
down_revision = "0141_task_native_continuations"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("mission_contract_revisions", sa.Column("clarification_json", sa.Text(), nullable=True))


def downgrade():
    used = op.get_bind().execute(sa.text(
        "SELECT 1 FROM mission_contract_revisions WHERE clarification_json IS NOT NULL LIMIT 1"))
    if used.first():
        raise RuntimeError("Refusing to discard contract clarification history")
    op.drop_column("mission_contract_revisions", "clarification_json")
