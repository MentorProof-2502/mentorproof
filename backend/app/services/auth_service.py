"""Registration business logic."""

import asyncio

from app.core.errors import AppError
from app.core.security import hash_password
from app.repositories.user_repository import UserRecord, user_repository
from app.schemas.auth import RegisterRequest


async def register_user(data: RegisterRequest) -> UserRecord:
    # Hash first (in a thread, it is CPU-heavy), then check and create
    # without yielding in between.
    password_hash = await asyncio.to_thread(hash_password, data.password)

    if await user_repository.get_by_email(data.email):
        raise AppError(
            409,
            "EMAIL_ALREADY_EXISTS",
            "Пользователь с таким email уже зарегистрирован",
        )
    return await user_repository.create(
        email=data.email,
        password_hash=password_hash,
        display_name=data.displayName,
    )