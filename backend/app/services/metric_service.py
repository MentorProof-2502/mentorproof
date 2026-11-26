"""Бизнес-логика расчёта репутации: Hard Skills, Soft Skills и Karma."""

from uuid import UUID

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.errors import AppError
from app.models.user_skill_metric import UserSkillMetric
from app.repositories import verification_repository
from app.repositories.catalog_repository import catalog_repository
from app.repositories.metric_repository import metric_repository
from app.repositories.user_repository import user_repository

_SOFT_SKILLS_DESCRIPTION = "Среднее арифметическое критерия Коммуникация"


async def _ensure_active_user(user_id: UUID) -> None:
    user = await user_repository.get_by_id(user_id)
    if user is None or user.status != "active":
        raise AppError(404, "USER_NOT_FOUND", "Пользователь не найден")


def _format_hard_skill(metric: UserSkillMetric, skill_name: str, verified: bool) -> dict:
    average_score = (
        round(float(metric.hard_skill_score), 2)
        if metric.hard_skill_score is not None
        and metric.review_count >= settings.MIN_REVIEWS_FOR_SCORE
        else None
    )
    return {
        "skillId": metric.skill_tag_id,
        "skillName": skill_name,
        "completedSessionsCount": metric.completed_sessions_count,
        "uniqueLearnersCount": metric.unique_students_count,
        "reviewsCount": metric.review_count,
        "averageScore": average_score,
        "status": "available" if average_score is not None else "insufficient_data",
        "isExpertVerified": verified,
    }


def _empty_hard_skill(skill_id: UUID, skill_name: str, verified: bool) -> dict:
    return {
        "skillId": skill_id,
        "skillName": skill_name,
        "completedSessionsCount": 0,
        "uniqueLearnersCount": 0,
        "reviewsCount": 0,
        "averageScore": None,
        "status": "insufficient_data",
        "isExpertVerified": verified,
    }


async def _get_hard_skills(user_id: UUID) -> list[dict]:
    skill_rows = await metric_repository.list_user_skill_metrics(user_id)
    async with AsyncSessionLocal() as db:
        verified_skills = await verification_repository.list_verified_skills(db, user_id)
    skills = {
        metric.skill_tag_id: _format_hard_skill(
            metric, name, metric.skill_tag_id in verified_skills
        )
        for metric, name in skill_rows
    }
    for skill_id, (_, name) in verified_skills.items():
        skills.setdefault(skill_id, _empty_hard_skill(skill_id, name, True))
    return list(skills.values())


async def award_karma_for_post(user_id: UUID, post_id: UUID) -> bool:
    """Начисляет Karma автору за создание публикации."""
    return await metric_repository.record_karma_event(
        user_id=user_id,
        event_type="POST_CREATED",
        points=settings.KARMA_POST_CREATED,
        source_type="post",
        source_id=post_id,
        idempotency_key=f"post:{post_id}",
    )


async def award_karma_for_comment(user_id: UUID, comment_id: UUID) -> bool:
    """Начисляет Karma автору за написание комментария."""
    return await metric_repository.record_karma_event(
        user_id=user_id,
        event_type="COMMENT_CREATED",
        points=settings.KARMA_COMMENT_CREATED,
        source_type="comment",
        source_id=comment_id,
        idempotency_key=f"comment:{comment_id}",
    )


async def award_karma_for_comment_reaction(
    author_id: UUID,
    reactor_id: UUID,
    comment_id: UUID,
) -> bool:
    """Идемпотентно начисляет Karma автору за реакцию пользователя на комментарий."""
    return await metric_repository.record_karma_event(
        user_id=author_id,
        event_type="COMMENT_REACTION_RECEIVED",
        points=settings.KARMA_COMMENT_REACTION_RECEIVED,
        source_type="comment",
        source_id=comment_id,
        idempotency_key=f"reaction:{reactor_id}:{comment_id}",
    )


async def recalculate_hard_skill(user_id: UUID, skill_id: UUID) -> UserSkillMetric:
    """Пересчитывает Hard Skills ментора по конкретному навыку."""
    return await metric_repository.recalculate_hard_skill(user_id, skill_id)


async def recalculate_soft_skill(user_id: UUID) -> None:
    """Пересчитывает Soft Skills ментора по всем завершённым сессиям."""
    await metric_repository.recalculate_soft_skill(user_id)


async def recalculate_mentor_metrics(user_id: UUID, skill_id: UUID) -> None:
    """Пересчитывает Hard Skills по навыку и общий показатель Soft Skills ментора."""
    await metric_repository.recalculate_hard_skill(user_id, skill_id)
    await metric_repository.recalculate_soft_skill(user_id)


async def get_user_metrics(user_id: UUID) -> dict:
    """Возвращает сводку всех репутационных показателей пользователя."""
    await _ensure_active_user(user_id)

    user_metric = await metric_repository.get_user_metric(user_id)
    completed_sessions, reviews_count = await metric_repository.get_session_review_totals(user_id)

    soft_value = (
        round(float(user_metric.soft_skill_score), 2)
        if user_metric is not None
        and user_metric.soft_skill_score is not None
        and reviews_count >= settings.MIN_REVIEWS_FOR_SCORE
        else None
    )

    return {
        "userId": user_id,
        "completedSessionsCount": completed_sessions,
        "reviewsCount": reviews_count,
        "softSkills": {
            "value": soft_value,
            "status": "available" if soft_value is not None else "insufficient_data",
            "description": _SOFT_SKILLS_DESCRIPTION,
        },
        "karma": user_metric.global_karma if user_metric is not None else 0,
        "hardSkills": await _get_hard_skills(user_id),
    }


async def get_user_skills(user_id: UUID) -> dict:
    """Возвращает список практикуемых навыков пользователя с их статистикой."""
    await _ensure_active_user(user_id)
    return {
        "userId": user_id,
        "items": await _get_hard_skills(user_id),
    }


async def get_user_skill_metrics(user_id: UUID, skill_id: UUID) -> dict:
    """Возвращает детальную статистику пользователя по конкретному навыку."""
    await _ensure_active_user(user_id)

    skill = await catalog_repository.get_skill_by_id(skill_id)
    if skill is None:
        raise AppError(404, "SKILL_NOT_FOUND", "Навык не найден")

    row = await metric_repository.get_user_skill_metric(user_id, skill_id)
    async with AsyncSessionLocal() as db:
        verified = bool(await verification_repository.list_verified_skills(db, user_id, skill_id))
    if row is None:
        return _empty_hard_skill(skill.id, skill.name, verified)

    metric, skill_name = row
    return _format_hard_skill(metric, skill_name, verified)
