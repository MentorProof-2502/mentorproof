
"""Pydantic-схемы для профиля пользователя."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProfileUpdateRequest(BaseModel):
    """Поля, которые пользователь может изменить."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    displayName: str | None = Field(default=None, min_length=1, max_length=50)
    avatarUrl: str | None = Field(default=None, max_length=2048)
    bio: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=100)


class ProfileResponse(BaseModel):
    """Данные профиля, возвращаемые API."""

    userId: UUID
    displayName: str
    avatarUrl: str | None
    bio: str | None
    location: str | None
    updatedAt: datetime


class PublicProfileResponse(BaseModel):
    """Публичная карточка пользователя."""

    userId: UUID
    displayName: str
    avatarUrl: str | None
    bio: str | None
    location: str | None
