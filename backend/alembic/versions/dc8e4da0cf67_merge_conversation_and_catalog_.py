"""merge conversation and catalog migrations

Revision ID: dc8e4da0cf67
Revises: 1c83ddf09b61, 5c9d203ef73b
Create Date: 2026-11-22 21:25:40.374614

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dc8e4da0cf67'
down_revision: Union[str, Sequence[str], None] = ('1c83ddf09b61', '5c9d203ef73b')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
