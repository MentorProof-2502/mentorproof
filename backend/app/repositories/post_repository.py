"""Временное in-memory хранилище публикаций. To be replaced with PostgreSQL."""

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.repositories.comment_repository import comment_repository


@dataclass
class PostRecord:
    id: UUID
    author_id: UUID
    category_id: UUID
    skill_id: UUID | None
    title: str
    content: str
    status: str
    created_at: datetime
    updated_at: datetime


# TODO(BACKEND-7): временное хранилище в памяти, как и user/catalog репозитории.
# Заменить на PostgreSQL-репозиторий (HubPost + skill_id) после появления
# моделей User, Category, SkillTag и Comment.
class InMemoryPostRepository:
    def __init__(self) -> None:
        self._posts: dict[UUID, PostRecord] = {}

    async def create(
        self,
        author_id: UUID,
        category_id: UUID,
        skill_id: UUID | None,
        title: str,
        content: str,
    ) -> PostRecord:
        now = datetime.now(timezone.utc)
        record = PostRecord(
            id=uuid4(),
            author_id=author_id,
            category_id=category_id,
            skill_id=skill_id,
            title=title,
            content=content,
            status="published",
            created_at=now,
            updated_at=now,
        )
        self._posts[record.id] = record
        return record

    async def get_by_id(self, post_id: UUID) -> PostRecord | None:
        return self._posts.get(post_id)

    async def count_comments_by_post_ids(self, post_ids: set[UUID]) -> dict[UUID, int]:
        return await comment_repository.count_by_post_ids(post_ids)

    async def list_posts(
        self,
        category_id: UUID | None = None,
        skill_id: UUID | None = None,
        author_id: UUID | None = None,
        search: str | None = None,
        limit: int = 20,
        cursor: UUID | None = None,
    ) -> tuple[list[PostRecord], str | None]:
        """Опубликованные посты: новые первыми, курсор — id последнего поста."""
        posts = [p for p in self._posts.values() if p.status == "published"]

        if category_id is not None:
            posts = [p for p in posts if p.category_id == category_id]
        if skill_id is not None:
            posts = [p for p in posts if p.skill_id == skill_id]
        if author_id is not None:
            posts = [p for p in posts if p.author_id == author_id]
        if search:
            needle = search.casefold()
            posts = [
                p for p in posts if needle in p.title.casefold() or needle in p.content.casefold()
            ]

        posts.sort(key=lambda p: (p.created_at, str(p.id)), reverse=True)

        if cursor is not None:
            index = next((i for i, p in enumerate(posts) if p.id == cursor), None)
            if index is None:
                raise ValueError("Некорректный cursor")
            posts = posts[index + 1 :]

        has_more = len(posts) > limit
        result = posts[:limit]
        next_cursor = str(result[-1].id) if has_more and result else None
        return result, next_cursor


post_repository = InMemoryPostRepository()
