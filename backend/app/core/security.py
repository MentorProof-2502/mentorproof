"""Security utilities: password hashing and JWT token handling."""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import Argon2Error, VerifyMismatchError

from app.core.config import settings

_hasher = PasswordHasher()
# Заранее посчитанный хеш для выравнивания времени ответа при входе несуществующего пользователя
DUMMY_PASSWORD_HASH = _hasher.hash("mentorproof-dummy-password-for-timing-protection")

ALGORITHM = "HS256"
TOKEN_TYPE = "Bearer"

# Реестр отозванных идентификаторов токенов (jti -> exp timestamp)
_revoked_tokens: dict[str, int] = {}


def hash_password(password: str) -> str:
    """Хеширование пароля с использованием Argon2."""
    return _hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Проверка совпадения сырого пароля с сохранённым хешем."""
    try:
        return _hasher.verify(hashed_password, password)
    except (VerifyMismatchError, Argon2Error):
        return False


def create_token(
    subject: str | UUID,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    """Генерация JWT-токена с указанным типом и временем жизни."""
    now = datetime.now(UTC)
    expire = now + expires_delta
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "jti": uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(subject: str | UUID) -> str:
    """Выпуск короткоживущего access-токена."""
    return create_token(
        subject=subject,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(subject: str | UUID) -> str:
    """Выпуск долгоживущего refresh-токена."""
    return create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str) -> dict[str, Any]:
    """Декодирование и валидация JWT-токена."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])


def revoke_token_payload(payload: dict[str, Any]) -> None:
    """Помечает токен (по его jti) как отозванный до истечения срока действия."""
    now_ts = int(datetime.now(UTC).timestamp())
    expired_keys = [k for k, exp_ts in _revoked_tokens.items() if exp_ts <= now_ts]
    for k in expired_keys:
        _revoked_tokens.pop(k, None)

    jti = payload.get("jti")
    if jti:
        exp_ts = int(payload.get("exp") or (now_ts + settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400))
        _revoked_tokens[str(jti)] = exp_ts


def is_token_revoked(payload: dict[str, Any]) -> bool:
    """Проверяет, был ли токен отозван."""
    jti = payload.get("jti")
    if not jti:
        return False
    exp_ts = _revoked_tokens.get(str(jti))
    if exp_ts is None:
        return False
    if exp_ts <= int(datetime.now(UTC).timestamp()):
        _revoked_tokens.pop(str(jti), None)
        return False
    return True
