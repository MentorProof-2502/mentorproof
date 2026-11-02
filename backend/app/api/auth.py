"""Authentication endpoints."""

from fastapi import APIRouter

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
    RefreshRequest,
    RefreshResponse,
    RegisterRequest,
    RegisterResponse,
)
from app.services.auth_service import (
    login_user,
    logout_user,
    refresh_tokens,
    register_user,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(data: RegisterRequest):
    """Регистрация нового пользователя."""
    user = await register_user(data)
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "displayName": user.display_name,
            "status": user.status,
            "createdAt": user.created_at,
        }
    }


@router.post("/login", response_model=LoginResponse, status_code=200)
async def login(data: LoginRequest):
    """Вход пользователя в систему с получением JWT-токенов."""
    return await login_user(data)


@router.post("/refresh", response_model=RefreshResponse, status_code=200)
async def refresh(data: RefreshRequest):
    """Обновление access-токена по валидному refresh-токену."""
    return await refresh_tokens(data)


@router.post("/logout", response_model=LogoutResponse, status_code=200)
async def logout(data: LogoutRequest = LogoutRequest()):
    """Завершение текущей сессии пользователя."""
    return await logout_user(data)
