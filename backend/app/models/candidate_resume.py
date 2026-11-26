"""Редактируемые поля резюме кандидата."""

from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin


class CandidateResume(TimestampMixin, Base):
    __tablename__ = "candidate_resumes"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'published', 'hidden')", name="ck_resumes_status"),
        CheckConstraint("visibility IN ('private', 'public')", name="ck_resumes_visibility"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    professional_title: Mapped[str | None] = mapped_column(String(255))
    summary: Mapped[str | None] = mapped_column(Text)
    experience_description: Mapped[str | None] = mapped_column(Text)
    education: Mapped[str | None] = mapped_column(Text)
    portfolio_url: Mapped[str | None] = mapped_column(Text)
    other_links: Mapped[list[str] | None] = mapped_column(JSONB(none_as_null=True))
    job_preferences: Mapped[str | None] = mapped_column(JSONB(none_as_null=True))
    visibility: Mapped[str] = mapped_column(String(20), server_default="private")
    status: Mapped[str] = mapped_column(String(20), server_default="draft")
