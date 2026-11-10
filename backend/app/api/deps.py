"""FastAPI dependencies for authentication and authorization."""

from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.errors import AppError
from app.core.security import decode_token, is_token_revoked
from app.repositories.user_repository import UserRecord, user_repository

http_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
) -> UserRecord:
    """Зависимость для аутентификации пользователя по Bearer JWT access-токену."""
    if not credentials or not credentials.credentials:
        raise AppError(
            status_code=401,
            code="UNAUTHORIZED",
            message="Требуется авторизация",
        )

    token = credentials.credentials

    try:
        payload = decode_token(token)
    except (jwt.PyJWTError, ValueError) as err:
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Недействительный или истёкший токен",
        ) from err

    # Проверка типа токена: эндпоинты требуют access-токен
    token_type = payload.get("type")
    if token_type != "access":
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN_TYPE",
            message="Переданный токен не является access-токеном",
        )

    if is_token_revoked(payload):
        raise AppError(
            status_code=401,
            code="TOKEN_REVOKED",
            message="Токен был отозван",
        )

    user_id_raw = payload.get("sub")
    if not user_id_raw:
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN",
            message="В токене отсутствует идентификатор пользователя",
        )

    try:
        user_id = UUID(str(user_id_raw))
    except (ValueError, TypeError):
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Некорректный идентификатор пользователя в токене",
        )

    user = await user_repository.get_by_id(user_id)
    if not user:
        raise AppError(
            status_code=401,
            code="USER_NOT_FOUND",
            message="Пользователь не найден",
        )

    if user.status != "active":
        raise AppError(
            status_code=403,
            code="ACCOUNT_INACTIVE",
            message="Учётная запись заблокирована или не активирована",
        )

    return user
