"""Эндпоинты экспертной верификации навыков."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.errors import AppError
from app.repositories.user_repository import UserRecord
from app.schemas.verification import (
    VerificationApplication,
    VerificationCreated,
    VerificationDecision,
    VerificationQueue,
    VerificationResult,
    VerificationStatus,
    VerifiedSkillsResponse,
)
from app.services import verification_service

router = APIRouter(prefix="/api/v1", tags=["expert-verifications"])
CurrentUser = Annotated[UserRecord, Depends(get_current_user)]
Database = Annotated[AsyncSession, Depends(get_db)]


def require_expert(user: CurrentUser) -> UserRecord:
    if user.role not in {"expert", "admin"}:
        raise AppError(403, "EXPERT_ROLE_REQUIRED", "Требуется роль эксперта или администратора")
    return user


Expert = Annotated[UserRecord, Depends(require_expert)]


@router.post("/skills/{skillId}/verifications", response_model=VerificationCreated, status_code=201)
async def submit_verification(
    skillId: UUID, data: VerificationApplication, user: CurrentUser, db: Database
) -> VerificationCreated:
    return await verification_service.apply_for_verification(db, user.id, skillId, data)


@router.get("/users/{userId}/verifications", response_model=VerifiedSkillsResponse)
async def read_user_verifications(userId: UUID, db: Database) -> VerifiedSkillsResponse:
    return await verification_service.get_public_verifications(db, userId)


@router.get(
    "/expert/verifications",
    response_model=VerificationQueue,
    dependencies=[Depends(require_expert)],
)
async def read_queue(
    db: Database,
    status: VerificationStatus = "pending",
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: UUID | None = None,
) -> VerificationQueue:
    return await verification_service.get_queue(db, status, limit, cursor)


@router.post("/expert/verifications/{verificationId}/resolve", response_model=VerificationResult)
async def resolve_verification(
    verificationId: UUID, data: VerificationDecision, expert: Expert, db: Database
) -> VerificationResult:
    return await verification_service.resolve(db, verificationId, expert.id, data)
