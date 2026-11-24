"""PostgreSQL-репозиторий реакций на комментарии."""

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.database import AsyncSessionLocal
from app.models.reaction import Reaction


class PostgresReactionRepository:
    """Операции с таблицей reactions."""

    async def add_or_get(self, user_id: UUID, comment_id: UUID) -> tuple[Reaction, bool]:
        """Создаёт реакцию или возвращает существующую; флаг указывает, была ли она создана."""
        stmt = (
            pg_insert(Reaction)
            .values(user_id=user_id, comment_id=comment_id)
            .on_conflict_do_nothing(constraint="uq_reactions_user_comment")
            .returning(Reaction)
        )
        async with AsyncSessionLocal() as session:
            reaction = await session.scalar(stmt)
            if reaction is not None:
                await session.commit()
                return reaction, True

            existing = (
                await session.scalars(
                    select(Reaction).where(
                        Reaction.user_id == user_id,
                        Reaction.comment_id == comment_id,
                    )
                )
            ).one()
            return existing, False

    async def delete(self, user_id: UUID, comment_id: UUID) -> bool:
        """Удаляет реакцию пользователя с комментария. Возвращает True, если запись была."""
        stmt = (
            delete(Reaction)
            .where(Reaction.user_id == user_id, Reaction.comment_id == comment_id)
            .returning(Reaction.id)
        )
        async with AsyncSessionLocal() as session:
            deleted_id = await session.scalar(stmt)
            await session.commit()
        return deleted_id is not None

    async def count_by_comment_ids(self, comment_ids: set[UUID]) -> dict[UUID, int]:
        """Возвращает количество реакций для набора комментариев одним запросом."""
        if not comment_ids:
            return {}
        query = (
            select(Reaction.comment_id, func.count(Reaction.id))
            .where(Reaction.comment_id.in_(comment_ids))
            .group_by(Reaction.comment_id)
        )
        async with AsyncSessionLocal() as session:
            rows = (await session.execute(query)).all()
        return {comment_id: int(count) for comment_id, count in rows}


reaction_repository = PostgresReactionRepository()
