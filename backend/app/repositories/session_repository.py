"""PostgreSQL repository for learning sessions."""

from uuid import UUID, uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.session import Session
from app.models.user import User


class PostgresSessionRepository:
    """Репозиторий учебных сессий на базе PostgreSQL."""

    @staticmethod
    def _session_options():
        return (
            selectinload(Session.mentor).selectinload(User.profile),
            selectinload(Session.student).selectinload(User.profile),
            selectinload(Session.skill_tag),
            selectinload(Session.review),
        )

    async def get_by_id(
        self,
        session_id: UUID,
        db: AsyncSession,
        *,
        for_update: bool = False,
    ) -> Session | None:
        """Возвращает сессию по ID с загруженными участниками, навыком и отзывом."""
        stmt = select(Session).options(*self._session_options()).where(Session.id == session_id)
        if for_update:
            stmt = stmt.with_for_update()
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_session(
        self,
        *,
        mentor_id: UUID,
        student_id: UUID,
        skill_tag_id: UUID,
        conversation_id: UUID | None,
        topic: str,
        db: AsyncSession,
    ) -> Session:
        """Создаёт новую учебную сессию в статусе proposed."""
        session_obj = Session(
            id=uuid4(),
            mentor_id=mentor_id,
            student_id=student_id,
            skill_tag_id=skill_tag_id,
            conversation_id=conversation_id,
            topic=topic,
            status="proposed",
        )
        db.add(session_obj)
        await db.flush()
        loaded = await self.get_by_id(session_obj.id, db)
        assert loaded is not None
        return loaded

    async def list_user_sessions(
        self,
        *,
        user_id: UUID,
        role: str | None,
        status: str | None,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> tuple[list[Session], int]:
        """Возвращает страницу сессий пользователя и их общее количество."""
        filters = []
        if role == "mentor":
            filters.append(Session.mentor_id == user_id)
        elif role == "learner":
            filters.append(Session.student_id == user_id)
        else:
            filters.append(or_(Session.mentor_id == user_id, Session.student_id == user_id))

        if status is not None:
            filters.append(Session.status == status)

        total_stmt = select(func.count(Session.id)).where(*filters)
        total = int((await db.scalar(total_stmt)) or 0)

        stmt = (
            select(Session)
            .options(*self._session_options())
            .where(*filters)
            .order_by(Session.created_at.desc(), Session.id.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all()), total

    async def reload_session(
        self,
        session_obj: Session,
        db: AsyncSession,
    ) -> Session:
        """Сбрасывает изменения в БД и возвращает актуальный объект со связями."""
        await db.flush()
        db.expire(session_obj, ["skill_tag", "review"])
        loaded = await self.get_by_id(session_obj.id, db)
        assert loaded is not None
        return loaded


session_repository = PostgresSessionRepository()
