"""Эндпоинты комментариев к публикациям."""

from uuid import UUID

from fastapi import APIRouter, Depends, Response

from app.api.deps import get_current_user
from app.repositories.user_repository import UserRecord
from app.schemas.comment import (
    CommentCreateRequest,
    CommentListResponse,
    CommentResponse,
)
from app.services import comment_service

router = APIRouter(prefix="/api/v1", tags=["comments"])


@router.get("/posts/{postId}/comments", response_model=CommentListResponse)
async def read_comments(postId: UUID):
    """Список комментариев публикации с данными авторов."""
    return await comment_service.list_comments(postId)


@router.post(
    "/posts/{postId}/comments",
    response_model=CommentResponse,
    status_code=201,
)
async def create_comment(
    postId: UUID,
    data: CommentCreateRequest,
    current_user: UserRecord = Depends(get_current_user),
):
    """Добавить комментарий или ответ (parentId). Автор берётся из токена."""
    return await comment_service.create_comment(postId, data, current_user)


@router.delete("/comments/{commentId}", status_code=204)
async def delete_comment(
    commentId: UUID,
    current_user: UserRecord = Depends(get_current_user),
):
    """Удалить свой комментарий."""
    await comment_service.delete_comment(commentId, current_user)
    return Response(status_code=204)
