"""Временное in-memory хранилище категорий и навыков."""

from dataclasses import dataclass
from uuid import UUID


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


class InMemoryCatalogRepository:
    """Временный репозиторий категорий и навыков."""

    def __init__(self) -> None:
        self._categories: dict[UUID, CategoryRecord] = {}
        self._skills: dict[UUID, SkillRecord] = {}

    async def list_categories(self) -> list[CategoryRecord]:
        """Вернуть список всех категорий в алфавитном порядке."""
        return sorted(
            self._categories.values(),
            key=lambda category: (
                category.name.casefold(),
                str(category.id),
            ),
        )

    async def list_skills(
        self,
        category_id: UUID | None = None,
        query: str | None = None,
        limit: int = 20,
        cursor: UUID | None = None,
    ) -> tuple[list[SkillRecord], str | None]:
        """Вернуть отфильтрованный список активных навыков."""

        skills = [
            skill
            for skill in self._skills.values()
            if skill.status == "active"
            and skill.category_id in self._categories
        ]

        if category_id is not None:
            skills = [
                skill
                for skill in skills
                if skill.category_id == category_id
            ]

        if query:
            search_query = query.strip().casefold()

            skills = [
                skill
                for skill in skills
                if search_query in skill.name.casefold()
            ]

        skills.sort(
            key=lambda skill: (
                skill.name.casefold(),
                str(skill.id),
            )
        )

        if cursor is not None:
            cursor_index = next(
                (
                    index
                    for index, skill in enumerate(skills)
                    if skill.id == cursor
                ),
                None,
            )

            if cursor_index is None:
                raise ValueError("Некорректный cursor")

            skills = skills[cursor_index + 1:]

        has_more = len(skills) > limit
        result = skills[:limit]

        next_cursor = (
            str(result[-1].id)
            if has_more and result
            else None
        )

        return result, next_cursor

    async def get_category_by_id(
        self,
        category_id: UUID,
    ) -> CategoryRecord | None:
        """Найти категорию по идентификатору."""
        return self._categories.get(category_id)

    async def get_skill_by_id(
        self,
        skill_id: UUID,
    ) -> SkillRecord | None:
        """Найти навык по идентификатору."""
        return self._skills.get(skill_id)


catalog_repository = InMemoryCatalogRepository()
