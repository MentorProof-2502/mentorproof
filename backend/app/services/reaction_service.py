"""Бизнес-логика реакций на комментарии."""

from uuid import UUID

from app.core.errors import AppError
from app.models.comment import Comment
from app.repositories.comment_repository import comment_repository
from app.repositories.reaction_repository import reaction_repository
from app.repositories.user_repository import UserRecord
from app.services import metric_service


async def _ensure_published_comment(comment_id: UUID) -> Comment:
    comment = await comment_repository.get_by_id(comment_id)
    if comment is None or comment.status != "published":
        raise AppError(404, "COMMENT_NOT_FOUND", "Комментарий не найден")
    return comment


async def add_reaction(comment_id: UUID, current_user: UserRecord) -> dict:
    """Ставит положительную реакцию на комментарий и начисляет Karma его автору."""
    comment = await _ensure_published_comment(comment_id)
    if comment.author_id == current_user.id:
        raise AppError(403, "FORBIDDEN", "Нельзя ставить реакцию на собственный комментарий")

    reaction, _ = await reaction_repository.add_or_get(current_user.id, comment_id)
    await metric_service.award_karma_for_comment_reaction(
        author_id=comment.author_id,
        reactor_id=current_user.id,
        comment_id=comment_id,
    )
    return {
        "commentId": reaction.comment_id,
        "userId": reaction.user_id,
        "createdAt": reaction.created_at,
    }


async def remove_reaction(comment_id: UUID, current_user: UserRecord) -> None:
    """Снимает реакцию пользователя с комментария без списания Karma автора."""
    await _ensure_published_comment(comment_id)
    await reaction_repository.delete(current_user.id, comment_id)
