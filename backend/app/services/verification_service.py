"""Подача, рассмотрение и публичный просмотр экспертных подтверждений."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import ExpertVerification, User
from app.repositories import verification_repository
from app.repositories.catalog_repository import catalog_repository
from app.repositories.user_repository import user_repository
from app.schemas.verification import (
    VerificationApplication,
    VerificationCreated,
    VerificationDecision,
    VerificationPage,
    VerificationQueue,
    VerificationQueueItem,
    VerificationResult,
    VerificationStatus,
    VerifiedSkill,
    VerifiedSkillsResponse,
)


async def apply_for_verification(
    db: AsyncSession, user_id: UUID, skill_id: UUID, data: VerificationApplication
) -> VerificationCreated:
    skill = await catalog_repository.get_skill_by_id(skill_id, db)
    if skill is None or skill.status != "active":
        raise AppError(404, "SKILL_NOT_FOUND", "Навык не найден")

    # Serialize submissions even when the user has no verification row to lock yet.
    applicant = await db.scalar(
        select(User.id).where(User.id == user_id, User.status == "active").with_for_update()
    )
    if applicant is None:
        raise AppError(404, "USER_NOT_FOUND", "Пользователь не найден")
    existing = await db.scalar(
        select(ExpertVerification.id)
        .where(
            ExpertVerification.user_id == user_id,
            ExpertVerification.skill_tag_id == skill_id,
            or_(
                ExpertVerification.status == "pending",
                verification_repository.active_verification(),
            ),
        )
        .limit(1)
    )
    if existing is not None:
        raise AppError(409, "VERIFICATION_EXISTS", "Уже есть активная заявка или подтверждение")

    verification = ExpertVerification(
        user_id=user_id, skill_tag_id=skill_id, status="pending", comment=data.comment
    )
    db.add(verification)
    await db.commit()
    return VerificationCreated(
        id=verification.id,
        userId=user_id,
        skillId=skill_id,
        status="pending",
        createdAt=verification.created_at,
    )


async def get_public_verifications(db: AsyncSession, user_id: UUID) -> VerifiedSkillsResponse:
    user = await user_repository.get_by_id(user_id, db)
    if user is None or user.status != "active":
        raise AppError(404, "USER_NOT_FOUND", "Пользователь не найден")
    skills = await verification_repository.list_verified_skills(db, user_id)
    return VerifiedSkillsResponse(
        items=[
            VerifiedSkill(
                skillId=item.skill_tag_id,
                skillName=name,
                verifiedAt=item.verified_at,
                expiresAt=item.expires_at,
            )
            for item, name in skills.values()
            if item.verified_at is not None
        ]
    )


async def get_queue(
    db: AsyncSession, status: VerificationStatus, limit: int, cursor: UUID | None
) -> VerificationQueue:
    rows = await verification_repository.list_queue(db, status, limit, cursor)
    return VerificationQueue(
        items=[
            VerificationQueueItem.model_validate(
                {
                    "id": item.id,
                    "user_id": item.user_id,
                    "skill_tag_id": item.skill_tag_id,
                    "skillName": name,
                    "expert_id": item.expert_id,
                    "status": item.status,
                    "verified_at": item.verified_at,
                    "expires_at": item.expires_at,
                    "comment": item.comment,
                    "decision_comment": item.decision_comment,
                    "created_at": item.created_at,
                }
            )
            for item, name in rows[:limit]
        ],
        page=VerificationPage(
            limit=limit, nextCursor=rows[limit - 1][0].id if len(rows) > limit else None
        ),
    )


async def resolve(
    db: AsyncSession, verification_id: UUID, expert_id: UUID, data: VerificationDecision
) -> VerificationResult:
    item = await db.get(ExpertVerification, verification_id, with_for_update=True)
    if item is None:
        raise AppError(404, "VERIFICATION_NOT_FOUND", "Заявка не найдена")
    if item.user_id == expert_id:
        raise AppError(
            403, "SELF_VERIFICATION_FORBIDDEN", "Нельзя рассматривать собственную заявку"
        )
    if item.status != "pending":
        raise AppError(409, "VERIFICATION_ALREADY_RESOLVED", "Заявка уже рассмотрена")

    now = datetime.now(UTC)
    if data.expiresAt is not None and (data.decision != "verified" or data.expiresAt <= now):
        raise AppError(
            422, "INVALID_VERIFICATION_EXPIRATION", "Срок подтверждения должен быть в будущем"
        )
    item.status = data.decision
    item.expert_id = expert_id
    item.decision_comment = data.comment
    item.verified_at = now if data.decision == "verified" else None
    item.expires_at = data.expiresAt
    await db.commit()
    return VerificationResult.model_validate(item)
