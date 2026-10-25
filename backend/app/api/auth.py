"""Authentication endpoints."""

from fastapi import APIRouter

from app.schemas.auth import RegisterRequest, RegisterResponse
from app.services.auth_service import register_user

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(data: RegisterRequest):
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