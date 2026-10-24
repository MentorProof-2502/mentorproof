"""Registration business logic."""

from app.core.errors import AppError
from app.core.security import hash_password
from app.repositories.user_repository import UserRecord, user_repository
from app.schemas.auth import RegisterRequest


def register_user(data: RegisterRequest) -> UserRecord:
    if user_repository.get_by_email(data.email):
        raise AppError(
            409,
            "EMAIL_ALREADY_EXISTS",
            "Пользователь с таким email уже зарегистрирован",
        )
    return user_repository.create(
        email=data.email,
        password_hash=hash_password(data.password),
        display_name=data.displayName,
    )