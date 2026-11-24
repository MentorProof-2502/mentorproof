"""Эндпоинты репутационных показателей и статистики навыков пользователя."""

from uuid import UUID

from fastapi import APIRouter

from app.schemas.metric import (
    HardSkillMetricResponse,
    UserMetricsResponse,
    UserSkillsResponse,
)
from app.services import metric_service

router = APIRouter(prefix="/api/v1/users", tags=["metrics"])


@router.get("/{userId}/metrics", response_model=UserMetricsResponse)
async def read_user_metrics(userId: UUID):
    """Сводка показателей Hard Skills, Soft Skills и Karma пользователя."""
    return await metric_service.get_user_metrics(userId)


@router.get("/{userId}/skills", response_model=UserSkillsResponse)
async def read_user_skills(userId: UUID):
    """Список практикуемых навыков пользователя и статистика по ним."""
    return await metric_service.get_user_skills(userId)


@router.get("/{userId}/skills/{skillId}/metrics", response_model=HardSkillMetricResponse)
async def read_user_skill_metrics(userId: UUID, skillId: UUID):
    """Детальная статистика пользователя по конкретному навыку."""
    return await metric_service.get_user_skill_metrics(userId, skillId)
