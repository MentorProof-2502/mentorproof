"""Authentication and registration business logic."""

import asyncio
from uuid import UUID

import jwt
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.errors import AppError
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    is_token_revoked,
    revoke_token_payload,
    verify_password,
)
from app.repositories.user_repository import UserRecord, user_repository
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
    RefreshRequest,
    RefreshResponse,
    RegisterRequest,
    UserBriefResponse,
)


async def register_user(data: RegisterRequest) -> UserRecord:
    """Регистрация нового пользователя."""
    if await user_repository.get_by_email(data.email):
        raise AppError(
            409,
            "EMAIL_ALREADY_EXISTS",
            "Пользователь с таким email уже зарегистрирован",
        )

    password_hash = await asyncio.to_thread(hash_password, data.password)

    try:
        return await user_repository.create(
            email=data.email,
            password_hash=password_hash,
            display_name=data.displayName,
        )
    except IntegrityError as err:
        raise AppError(
            409,
            "EMAIL_ALREADY_EXISTS",
            "Пользователь с таким email уже зарегистрирован",
        ) from err


async def login_user(data: LoginRequest) -> LoginResponse:
    """Аутентификация пользователя по email и паролю."""
    user = await user_repository.get_by_email(data.email)
    target_hash = user.password_hash if user else DUMMY_PASSWORD_HASH

    is_valid_password = await asyncio.to_thread(verify_password, data.password, target_hash)
    if not user or not is_valid_password:
        raise AppError(
            401,
            "INVALID_CREDENTIALS",
            "Неверный адрес электронной почты или пароль",
        )

    if user.status != "active":
        raise AppError(
            403,
            "ACCOUNT_INACTIVE",
            "Учётная запись заблокирована или не активирована",
        )

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return LoginResponse(
        accessToken=access_token,
        refreshToken=refresh_token,
        tokenType="Bearer",
        expiresIn=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserBriefResponse(
            id=user.id,
            displayName=user.display_name,
        ),
    )


async def refresh_tokens(data: RefreshRequest) -> RefreshResponse:
    """Обновление пары токенов по refresh-токену."""
    try:
        payload = decode_token(data.refreshToken)
    except (jwt.PyJWTError, ValueError) as err:
        raise AppError(401, "INVALID_TOKEN", "Недействительный или истёкший токен") from err

    if payload.get("type") != "refresh":
        raise AppError(401, "INVALID_TOKEN_TYPE", "Переданный токен не является refresh-токеном")

    if is_token_revoked(payload):
        raise AppError(401, "TOKEN_REVOKED", "Токен был отозван")

    user_id_raw = payload.get("sub")
    if not user_id_raw:
        raise AppError(401, "INVALID_TOKEN", "В токене отсутствует идентификатор пользователя")

    try:
        user_id = UUID(user_id_raw)
    except ValueError as err:
        raise AppError(
            401, "INVALID_TOKEN", "Некорректный идентификатор пользователя в токене"
        ) from err

    user = await user_repository.get_by_id(user_id)
    if not user:
        raise AppError(401, "USER_NOT_FOUND", "Пользователь не найден")

    if user.status != "active":
        raise AppError(
            403,
            "ACCOUNT_INACTIVE",
            "Учётная запись заблокирована или не активирована",
        )

    revoke_token_payload(payload)
    new_access_token = create_access_token(user.id)
    new_refresh_token = create_refresh_token(user.id)

    return RefreshResponse(
        accessToken=new_access_token,
        refreshToken=new_refresh_token,
        tokenType="Bearer",
        expiresIn=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


async def logout_user(data: LogoutRequest) -> LogoutResponse:
    """Завершение пользовательской сессии с отзывом refresh-токена."""
    if data.refreshToken:
        try:
            payload = decode_token(data.refreshToken)
            revoke_token_payload(payload)
        except (jwt.PyJWTError, ValueError):
            pass

    return LogoutResponse(
        success=True,
        message="Успешный выход из системы",
    )
