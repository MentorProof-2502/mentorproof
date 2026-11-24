"""PostgreSQL repository for learning sessions."""

from uuid import UUID, uuid4

from sqlalchemy import or_, select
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
    ) -> Session | None:
        """Возвращает сессию по ID с загруженными участниками, навыком и отзывом."""
        result = await db.execute(
            select(Session).options(*self._session_options()).where(Session.id == session_id)
        )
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
        db: AsyncSession,
    ) -> list[Session]:
        """Возвращает список сессий пользователя с фильтрацией по роли и статусу."""
        stmt = select(Session).options(*self._session_options())

        if role == "mentor":
            stmt = stmt.where(Session.mentor_id == user_id)
        elif role == "learner":
            stmt = stmt.where(Session.student_id == user_id)
        else:
            stmt = stmt.where(or_(Session.mentor_id == user_id, Session.student_id == user_id))

        if status is not None:
            stmt = stmt.where(Session.status == status)

        stmt = stmt.order_by(Session.created_at.desc())
        result = await db.execute(stmt)
        return list(result.scalars().all())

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
