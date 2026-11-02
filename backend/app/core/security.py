"""Security utilities: password hashing and JWT token handling."""

import base64
import hashlib
import hmac
import json
import os
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

try:
    import jwt
except ImportError:
    jwt = None

_hasher = PasswordHasher()

# Секретный ключ и настройки токенов
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "mentorproof-super-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
TOKEN_TYPE = "Bearer"


def hash_password(password: str) -> str:
    """Хеширование пароля с использованием Argon2."""
    return _hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Проверка совпадения сырого пароля с сохранённым хешем."""
    try:
        return _hasher.verify(hashed_password, password)
    except (VerifyMismatchError, Exception):
        return False


def _b64_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def _b64_decode(data: str) -> bytes:
    padding = len(data) % 4
    if padding:
        data += "=" * (4 - padding)
    return base64.urlsafe_b64decode(data.encode("utf-8"))


def _encode_jwt_manual(payload: dict[str, Any], secret: str) -> str:
    header = {"alg": ALGORITHM, "typ": "JWT"}
    header_b64 = _b64_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    signature = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    signature_b64 = _b64_encode(signature)
    return f"{header_b64}.{payload_b64}.{signature_b64}"


def _decode_jwt_manual(token: str, secret: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Некорректный формат токена")

    header_b64, payload_b64, signature_b64 = parts
    try:
        signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
        expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
        actual_sig = _b64_decode(signature_b64)
    except Exception as err:
        raise ValueError(f"Некорректная структура подписи: {err}") from err

    if not hmac.compare_digest(expected_sig, actual_sig):
        raise ValueError("Недействительная подпись токена")

    try:
        payload_json = _b64_decode(payload_b64).decode("utf-8")
        payload = json.loads(payload_json)
    except Exception as err:
        raise ValueError(f"Некорректное содержимое полезной нагрузки: {err}") from err

    exp = payload.get("exp")
    if exp is not None:
        now_ts = datetime.now(timezone.utc).timestamp()
        if now_ts > exp:
            raise ValueError("Срок действия токена истёк")

    return payload


def create_token(
    subject: str | UUID,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    """Генерация JWT-токена с указанным типом и временем жизни."""
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }

    if jwt is not None:
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return _encode_jwt_manual(payload, SECRET_KEY)


def create_access_token(subject: str | UUID) -> str:
    """Выпуск короткоживущего access-токена (15 минут)."""
    return create_token(
        subject=subject,
        token_type="access",
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(subject: str | UUID) -> str:
    """Выпуск долгоживущего refresh-токена (7 дней)."""
    return create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str) -> dict[str, Any]:
    """Декодирование и валидация JWT-токена."""
    if jwt is not None:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return _decode_jwt_manual(token, SECRET_KEY)
