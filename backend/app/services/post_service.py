"""Бизнес-логика публикаций."""

from uuid import UUID

from app.core.errors import AppError
from app.repositories.catalog_repository import catalog_repository
from app.repositories.post_repository import PostRecord, post_repository
from app.repositories.user_repository import UserRecord, user_repository
from app.schemas.post import PostCreateRequest


async def _author(author_id: UUID) -> dict:
    user = await user_repository.get_by_id(author_id)
    return {
        "id": author_id,
        "displayName": user.display_name if user else "Неизвестный пользователь",
        "avatarUrl": user.avatar_url if user else None,
    }


async def _list_item(post: PostRecord) -> dict:
    return {
        "id": post.id,
        "author": await _author(post.author_id),
        "categoryId": post.category_id,
        "skillId": post.skill_id,
        "title": post.title,
        "content": post.content,
        "status": post.status,
        "commentsCount": await post_repository.count_comments(post.id),
        "createdAt": post.created_at,
    }


async def create_post(data: PostCreateRequest, current_user: UserRecord) -> dict:
    if await catalog_repository.get_category_by_id(data.categoryId) is None:
        raise AppError(404, "CATEGORY_NOT_FOUND", "Категория не найдена")

    if data.skillId is not None:
        skill = await catalog_repository.get_skill_by_id(data.skillId)
        if skill is None or skill.status != "active":
            raise AppError(404, "SKILL_NOT_FOUND", "Навык не найден")

    post = await post_repository.create(
        author_id=current_user.id,  # всегда из токена, не из тела запроса
        category_id=data.categoryId,
        skill_id=data.skillId,
        title=data.title,
        content=data.content,
    )
    return {
        "id": post.id,
        "authorId": post.author_id,
        "categoryId": post.category_id,
        "skillId": post.skill_id,
        "title": post.title,
        "content": post.content,
        "status": post.status,
        "createdAt": post.created_at,
    }


async def list_posts(
    category_id: UUID | None,
    skill_id: UUID | None,
    author_id: UUID | None,
    search: str | None,
    limit: int,
    cursor: UUID | None,
) -> dict:
    search = search.strip() if search else None
    try:
        posts, next_cursor = await post_repository.list_posts(
            category_id=category_id,
            skill_id=skill_id,
            author_id=author_id,
            search=search or None,
            limit=limit,
            cursor=cursor,
        )
    except ValueError as exc:
        raise AppError(400, "INVALID_CURSOR", "Передан некорректный курсор") from exc

    return {
        "items": [await _list_item(p) for p in posts],
        "page": {"limit": limit, "nextCursor": next_cursor},
    }


async def get_post(post_id: UUID) -> dict:
    post = await post_repository.get_by_id(post_id)
    if post is None or post.status != "published":
        raise AppError(404, "POST_NOT_FOUND", "Публикация не найдена")

    category = await catalog_repository.get_category_by_id(post.category_id)
    skill = (
        await catalog_repository.get_skill_by_id(post.skill_id)
        if post.skill_id
        else None
    )
    return {
        **await _list_item(post),
        "category": {"id": category.id, "name": category.name} if category else None,
        "tags": [{"id": skill.id, "name": skill.name}] if skill else [],
        "updatedAt": post.updated_at,
    }
