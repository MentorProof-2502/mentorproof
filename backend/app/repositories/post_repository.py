"""PostgreSQL-репозиторий публикаций."""

from uuid import UUID

from sqlalchemy import func, or_, select, tuple_

from app.core.database import AsyncSessionLocal
from app.models.comment import Comment
from app.models.hub_post import HubPost
from app.models.profile import Profile
from app.models.skill_tag import SkillTag


class PostgresPostRepository:
    async def create(
        self,
        author_id: UUID,
        category_id: UUID,
        skill_id: UUID | None,
        title: str,
        content: str,
    ) -> HubPost:
        post = HubPost(
            author_id=author_id,
            category_id=category_id,
            skill_id=skill_id,
            title=title,
            content=content,
        )
        async with AsyncSessionLocal() as session:
            session.add(post)
            await session.commit()
        return post

    async def get_by_id(self, post_id: UUID) -> HubPost | None:
        async with AsyncSessionLocal() as session:
            return await session.get(HubPost, post_id)

    async def count_comments_by_post_ids(self, post_ids: set[UUID]) -> dict[UUID, int]:
        if not post_ids:
            return {}
        query = (
            select(Comment.post_id, func.count())
            .where(Comment.post_id.in_(post_ids), Comment.status == "published")
            .group_by(Comment.post_id)
        )
        async with AsyncSessionLocal() as session:
            rows = await session.execute(query)
            return {post_id: count for post_id, count in rows}

    async def list_posts(
        self,
        category_id: UUID | None = None,
        skill_id: UUID | None = None,
        author_id: UUID | None = None,
        search: str | None = None,
        limit: int = 20,
        cursor: UUID | None = None,
    ) -> tuple[list[HubPost], str | None]:
        query = (
            select(HubPost)
            .outerjoin(SkillTag, HubPost.skill_id == SkillTag.id)
            .outerjoin(Profile, HubPost.author_id == Profile.user_id)
            .where(HubPost.status == "published")
        )
        if category_id is not None:
            query = query.where(HubPost.category_id == category_id)
        if skill_id is not None:
            query = query.where(HubPost.skill_id == skill_id)
        if author_id is not None:
            query = query.where(HubPost.author_id == author_id)
        if search:
            query = query.where(
                or_(
                    HubPost.title.icontains(search, autoescape=True),
                    HubPost.content.icontains(search, autoescape=True),
                    SkillTag.name.icontains(search, autoescape=True),
                    Profile.display_name.icontains(search, autoescape=True),
                )
            )

        async with AsyncSessionLocal() as session:
            if cursor is not None:
                anchor = await session.scalar(query.where(HubPost.id == cursor))
                if anchor is None:
                    raise ValueError("Некорректный cursor")
                query = query.where(
                    tuple_(HubPost.created_at, HubPost.id) < (anchor.created_at, anchor.id)
                )
            query = query.order_by(HubPost.created_at.desc(), HubPost.id.desc()).limit(limit + 1)
            posts = list(await session.scalars(query))

        page = posts[:limit]
        return page, str(page[-1].id) if page and len(posts) > limit else None


post_repository = PostgresPostRepository()
