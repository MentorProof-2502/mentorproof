
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class Conversation(TimestampMixin, Base):
    """Модель приватного диалога между двумя пользователями."""

    __tablename__ = "conversations"

    __table_args__ = (
        CheckConstraint(
            "participant_one_id <> participant_two_id",
            name="ck_conversation_different_participants",
        ),
        UniqueConstraint(
            "participant_one_id",
            "participant_two_id",
            name="uq_conversation_participants",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    participant_one_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    participant_two_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    participant_one: Mapped["User"] = relationship(
        "User",
        foreign_keys=[participant_one_id],
    )

    participant_two: Mapped["User"] = relationship(
        "User",
        foreign_keys=[participant_two_id],
    )
