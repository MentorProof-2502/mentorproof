
"""Business logic for user profiles."""

from datetime import datetime, timezone
from uuid import UUID

from app.core.errors import AppError
from app.repositories.user_repository import UserRecord, user_repository
from app.schemas.profile import ProfileUpdateRequest


def _profile_data(user: UserRecord) -> dict:
    """Prepare profile data for API response."""
    return {
        "userId": user.id,
        "displayName": user.display_name,
        "avatarUrl": user.avatar_url,
        "bio": user.bio,
        "location": user.location,
    }


async def get_my_profile(user: UserRecord) -> dict:
    """Return the current user's profile."""
    return {
        **_profile_data(user),
        "updatedAt": user.updated_at or user.created_at,
    }


async def update_my_profile(
    user: UserRecord,
    data: ProfileUpdateRequest,
) -> dict:
    """Update only fields provided in the request."""
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise AppError(
            status_code=400,
            code="EMPTY_PROFILE_UPDATE",
            message="Необходимо передать хотя бы одно поле для изменения",
        )

    if "displayName" in updates and updates["displayName"] is None:
        raise AppError(
            status_code=400,
            code="INVALID_DISPLAY_NAME",
            message="Имя профиля не может быть пустым",
        )

    updated_user = await user_repository.update_profile(user.id, updates)

    if updated_user is None:
        raise AppError(
            status_code=404,
            code="USER_NOT_FOUND",
            message="Пользователь не найден",
        )

    return {
        **_profile_data(updated_user),
        "updatedAt": datetime.now(timezone.utc),
    }


async def get_public_profile(user_id: UUID) -> dict:
    """Return a public user's profile card."""
    user = await user_repository.get_by_id(user_id)

    if user is None:
        raise AppError(
            status_code=404,
            code="USER_NOT_FOUND",
            message="Пользователь не найден",
        )

    return _profile_data(user)
