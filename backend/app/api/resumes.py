"""API резюме кандидата."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, http_bearer
from app.core.database import get_db
from app.repositories.user_repository import UserRecord
from app.schemas.resume import ResumeResponse, ResumeWrite
from app.services import resume_service

router = APIRouter(prefix="/api/v1/users", tags=["resumes"])
CurrentUser = Annotated[UserRecord, Depends(get_current_user)]
Database = Annotated[AsyncSession, Depends(get_db)]
Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(http_bearer)]


@router.get("/me/resume", response_model=ResumeResponse)
async def read_my_resume(user: CurrentUser, db: Database, response: Response):
    response.headers["Cache-Control"] = "private, no-store"
    return await resume_service.get_resume(db, user.id, user.id)


@router.put("/me/resume", response_model=ResumeResponse)
async def replace_my_resume(data: ResumeWrite, user: CurrentUser, db: Database):
    return await resume_service.save_resume(db, user.id, data, partial=False)


@router.patch("/me/resume", response_model=ResumeResponse)
async def edit_my_resume(data: ResumeWrite, user: CurrentUser, db: Database):
    return await resume_service.save_resume(db, user.id, data, partial=True)


@router.post("/me/resume/publish", response_model=ResumeResponse)
async def publish_my_resume(user: CurrentUser, db: Database):
    return await resume_service.set_status(db, user.id, "published")


@router.post("/me/resume/hide", response_model=ResumeResponse)
async def hide_my_resume(user: CurrentUser, db: Database):
    return await resume_service.set_status(db, user.id, "hidden")


@router.get("/{userId}/resume", response_model=ResumeResponse)
async def read_resume(userId: UUID, db: Database, credentials: Credentials, response: Response):
    user = await get_current_user(credentials) if credentials is not None else None
    response.headers["Cache-Control"] = "private, no-store"
    return await resume_service.get_resume(db, userId, user.id if user else None)
