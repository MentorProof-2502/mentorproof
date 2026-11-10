"""create hub_posts table

Revision ID: 7d2c4f1a9b3e
Revises: 4b8c910df62a
Create Date: 2026-11-10 23:05:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7d2c4f1a9b3e"
down_revision: str | Sequence[str] | None = "4b8c910df62a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "hub_posts",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("category_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default="published",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["categories.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_hub_posts_category_id"),
        "hub_posts",
        ["category_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_hub_posts_created_at"),
        "hub_posts",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_hub_posts_user_id"),
        "hub_posts",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_hub_posts_user_id"), table_name="hub_posts")
    op.drop_index(op.f("ix_hub_posts_created_at"), table_name="hub_posts")
    op.drop_index(op.f("ix_hub_posts_category_id"), table_name="hub_posts")
    op.drop_table("hub_posts")
