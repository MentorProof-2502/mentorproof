"""Запросы к данным экспертной верификации."""

from uuid import UUID

from sqlalchemy import func, or_, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import ExpertVerification, SkillTag
from app.schemas.verification import VerificationStatus


def active_verification():
    return (
        (ExpertVerification.status == "verified")
        & (ExpertVerification.verified_at <= func.now())
        & or_(ExpertVerification.expires_at.is_(None), ExpertVerification.expires_at > func.now())
    )


async def list_verified_skills(
    db: AsyncSession, user_id: UUID, skill_id: UUID | None = None
) -> dict[UUID, tuple[ExpertVerification, str]]:
    query = (
        select(ExpertVerification, SkillTag.name)
        .join(SkillTag, SkillTag.id == ExpertVerification.skill_tag_id)
        .where(ExpertVerification.user_id == user_id, active_verification())
        .order_by(
            SkillTag.name, ExpertVerification.verified_at.desc(), ExpertVerification.id.desc()
        )
    )
    if skill_id is not None:
        query = query.where(ExpertVerification.skill_tag_id == skill_id)
    skills: dict[UUID, tuple[ExpertVerification, str]] = {}
    for verification, name in await db.execute(query):
        skills.setdefault(verification.skill_tag_id, (verification, name))
    return skills


async def list_queue(
    db: AsyncSession, status: VerificationStatus, limit: int, cursor: UUID | None
) -> list[tuple[ExpertVerification, str]]:
    query = (
        select(ExpertVerification, SkillTag.name)
        .join(SkillTag, SkillTag.id == ExpertVerification.skill_tag_id)
        .where(ExpertVerification.status == status)
    )
    if cursor is not None:
        cursor_row = await db.get(ExpertVerification, cursor)
        if cursor_row is None:
            raise AppError(400, "INVALID_CURSOR", "Некорректный курсор списка заявок")
        query = query.where(
            tuple_(ExpertVerification.created_at, ExpertVerification.id)
            > tuple_(cursor_row.created_at, cursor_row.id)
        )
    rows = await db.execute(
        query.order_by(ExpertVerification.created_at, ExpertVerification.id).limit(limit + 1)
    )
    return [(verification, name) for verification, name in rows]
