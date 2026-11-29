"""Схемы отзывов об учебных сессиях."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreateRequest(BaseModel):
    """Данные для создания отзыва."""

    model_config = ConfigDict(str_strip_whitespace=True)

    knowledgeScore: int = Field(ge=1, le=5)
    communicationScore: int = Field(ge=1, le=5)
    effectivenessScore: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=2000)


class ReviewScoresResponse(BaseModel):
    """Оценки по трём критериям."""

    knowledge: int
    communication: int
    effectiveness: int


class ReviewResponse(BaseModel):
    """Полная информация об отзыве."""

    id: UUID
    sessionId: UUID
    authorId: UUID
    recipientId: UUID
    skillId: UUID
    scores: ReviewScoresResponse
    comment: str | None
    createdAt: datetime


class ReviewListResponse(BaseModel):
    """Список отзывов пользователя."""

    items: list[ReviewResponse]
