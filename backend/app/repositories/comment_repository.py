"""Временное in-memory хранилище комментариев. To be replaced with PostgreSQL."""

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class CommentRecord:
    id: UUID
    post_id: UUID
    author_id: UUID
    parent_id: UUID | None
    content: str
    status: str
    created_at: datetime
    updated_at: datetime


# TODO(BACKEND-8): временное хранилище в памяти, как и остальные репозитории.
# Заменить на PostgreSQL-репозиторий после появления модели Comment.
class InMemoryCommentRepository:
    def __init__(self) -> None:
        self._comments: dict[UUID, CommentRecord] = {}

    async def create(
        self,
        post_id: UUID,
        author_id: UUID,
        parent_id: UUID | None,
        content: str,
    ) -> CommentRecord:
        now = datetime.now(timezone.utc)
        record = CommentRecord(
            id=uuid4(),
            post_id=post_id,
            author_id=author_id,
            parent_id=parent_id,
            content=content,
            status="published",
            created_at=now,
            updated_at=now,
        )
        self._comments[record.id] = record
        return record

    async def get_by_id(self, comment_id: UUID) -> CommentRecord | None:
        return self._comments.get(comment_id)

    async def list_by_post(self, post_id: UUID) -> list[CommentRecord]:
        """Опубликованные комментарии поста в хронологическом порядке."""
        comments = [
            c for c in self._comments.values()
            if c.post_id == post_id and c.status == "published"
        ]
        comments.sort(key=lambda c: (c.created_at, str(c.id)))
        return comments

    async def count_by_post(self, post_id: UUID) -> int:
        return len(await self.list_by_post(post_id))

    async def mark_deleted(self, comment_id: UUID) -> None:
        comment = self._comments.get(comment_id)
        if comment is not None:
            comment.status = "deleted"
            comment.updated_at = datetime.now(timezone.utc)


comment_repository = InMemoryCommentRepository()
