"""Keep expert decisions separate from application comments."""

import sqlalchemy as sa
from alembic import op

revision = "90d1410e6402"
down_revision = "8d89f4c1a630"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("expert_verifications", sa.Column("decision_comment", sa.Text()))


def downgrade() -> None:
    op.drop_column("expert_verifications", "decision_comment")
