
"""prevent duplicate pending invitations

Revision ID: 6d0ae85c5ffc
Revises: dc8e4da0cf67
"""

from typing import Sequence, Union

from alembic import op

revision: str = "6d0ae85c5ffc"
down_revision: Union[str, Sequence[str], None] = "dc8e4da0cf67"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE UNIQUE INDEX uq_pending_invitation_user_pair
        ON conversation_invitations (
            LEAST(sender_id, recipient_id),
            GREATEST(sender_id, recipient_id)
        )
        WHERE status = 'pending'
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP INDEX uq_pending_invitation_user_pair"
    )
