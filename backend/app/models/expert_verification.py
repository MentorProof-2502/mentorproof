"""Записи экспертной верификации навыков."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin


class ExpertVerification(TimestampMixin, Base):
    __tablename__ = "expert_verifications"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'verified', 'rejected', 'revoked')",
            name="ck_expert_verifications_status",
        ),
        CheckConstraint("user_id <> expert_id", name="ck_expert_verifications_different_users"),
        CheckConstraint("expires_at > verified_at", name="ck_expert_verifications_expiration"),
        CheckConstraint(
            "status <> 'verified' OR (expert_id IS NOT NULL AND verified_at IS NOT NULL)",
            name="ck_expert_verifications_decision",
        ),
        Index("ix_expert_verifications_user_skill", "user_id", "skill_tag_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    skill_tag_id: Mapped[UUID] = mapped_column(ForeignKey("skill_tags.id", ondelete="CASCADE"))
    expert_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), server_default="pending")
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    comment: Mapped[str | None] = mapped_column(Text)
    decision_comment: Mapped[str | None] = mapped_column(Text)
