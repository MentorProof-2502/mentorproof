"""PostgreSQL catalog repository implementation for categories and skills."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.models.category import Category
from app.models.skill_tag import SkillTag

@dataclass
class CategoryRecord:
    """Запись тематической категории."""

    id: UUID
    name: str
    description: str | None = None
    parent_id: UUID | None = None


@dataclass
class SkillRecord:
    """Запись навыка."""

    id: UUID
    category_id: UUID
    name: str
    description: str | None = None
    status: str = "active"


class PostgresCatalogRepository:
    """Репозиторий категорий и навыков на базе PostgreSQL и SQLAlchemy."""

    @staticmethod
    def _category_to_record(category: Category) -> CategoryRecord:
        return CategoryRecord(
            id=category.id,
            name=category.name,
            description=category.description,
            parent_id=category.parent_id,
        )

    @staticmethod
    def _skill_to_record(skill: SkillTag) -> SkillRecord:
        return SkillRecord(
            id=skill.id,
            category_id=skill.category_id,
            name=skill.name,
            description=skill.description,
            status=skill.status,
        )

    async def list_categories(
        self,
        session: AsyncSession | None = None,
    ) -> list[CategoryRecord]:
        """Вернуть список всех категорий."""
        if session is not None:
            return await self._list_categories(session)
        async with AsyncSessionLocal() as s:
            return await self._list_categories(s)

    async def _list_categories(
        self,
        session: AsyncSession,
    ) -> list[CategoryRecord]:
        stmt = select(Category).order_by(Category.name)
        result = await session.execute(stmt)
        categories = result.scalars().all()
        return [self._category_to_record(c) for c in categories]

    async def get_category_by_id(
        self,
        category_id: UUID,
        session: AsyncSession | None = None,
    ) -> CategoryRecord | None:
        """Найти категорию по идентификатору."""
        if session is not None:
            return await self._get_category_by_id(session, category_id)
        async with AsyncSessionLocal() as s:
            return await self._get_category_by_id(s, category_id)

    async def _get_category_by_id(
        self,
        session: AsyncSession,
        category_id: UUID,
    ) -> CategoryRecord | None:
        stmt = select(Category).where(Category.id == category_id)
        result = await session.execute(stmt)
        category = result.scalar_one_or_none()
        if category is None:
            return None
        return self._category_to_record(category)

    async def list_skills(
        self,
        category_id: UUID | None = None,
        query: str | None = None,
        limit: int = 20,
        cursor: UUID | None = None,
        session: AsyncSession | None = None,
    ) -> tuple[list[SkillRecord], str | None]:
        """Вернуть отфильтрованный список активных навыков с пагинацией.

        Raises:
            ValueError: Если ``limit < 1`` или передан некорректный ``cursor``.
        """
        if session is not None:
            return await self._list_skills(
                session,
                category_id=category_id,
                query=query,
                limit=limit,
                cursor=cursor,
            )
        async with AsyncSessionLocal() as s:
            return await self._list_skills(
                s,
                category_id=category_id,
                query=query,
                limit=limit,
                cursor=cursor,
            )

    async def _list_skills(
        self,
        session: AsyncSession,
        category_id: UUID | None = None,
        query: str | None = None,
        limit: int = 20,
        cursor: UUID | None = None,
    ) -> tuple[list[SkillRecord], str | None]:
        if limit < 1:
            raise ValueError("limit должен быть больше 0")

        stmt = select(SkillTag).where(SkillTag.status == "active")

        if category_id is not None:
            stmt = stmt.where(SkillTag.category_id == category_id)

        if query:
            search_query = query.strip()
            if search_query:
                escaped_query = (
                    search_query.replace("\\", "\\\\")
                    .replace("%", "\\%")
                    .replace("_", "\\_")
                )
                stmt = stmt.where(SkillTag.name.ilike(f"%{escaped_query}%", escape="\\"))

        if cursor is not None:
            # Проверяем существование активного навыка для курсора
            cursor_check = await session.execute(
                select(SkillTag.id).where(
                    SkillTag.id == cursor,
                    SkillTag.status == "active",
                )
            )
            if cursor_check.scalar_one_or_none() is None:
                raise ValueError("Некорректный cursor")

            stmt = stmt.where(SkillTag.id > cursor)

        # Сортировка по id и выборка на 1 больше limit для проверки наличия следующей страницы
        stmt = stmt.order_by(SkillTag.id).limit(limit + 1)
        result = await session.execute(stmt)
        skills = list(result.scalars().all())

        has_more = len(skills) > limit
        page_items = skills[:limit]

        next_cursor = str(page_items[-1].id) if has_more and page_items else None
        records = [self._skill_to_record(skill) for skill in page_items]

        return records, next_cursor

    async def get_skill_by_id(
        self,
        skill_id: UUID,
        session: AsyncSession | None = None,
    ) -> SkillRecord | None:
        """Найти навык по идентификатору."""
        if session is not None:
            return await self._get_skill_by_id(session, skill_id)
        async with AsyncSessionLocal() as s:
            return await self._get_skill_by_id(s, skill_id)

    async def _get_skill_by_id(
        self,
        session: AsyncSession,
        skill_id: UUID,
    ) -> SkillRecord | None:
        stmt = select(SkillTag).where(SkillTag.id == skill_id)
        result = await session.execute(stmt)
        skill = result.scalar_one_or_none()
        if skill is None:
            return None
        return self._skill_to_record(skill)


catalog_repository = PostgresCatalogRepository()
