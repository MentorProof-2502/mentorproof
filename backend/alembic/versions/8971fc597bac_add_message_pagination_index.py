
"""add message pagination index

Revision ID: 8971fc597bac
Revises: 6d0ae85c5ffc
"""

from typing import Sequence, Union

from alembic import op

revision: str = "8971fc597bac"
down_revision: Union[str, Sequence[str], None] = "6d0ae85c5ffc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_messages_conversation_created_id",
        "messages",
        ["conversation_id", "created_at", "id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_messages_conversation_created_id",
        table_name="messages",
    )
