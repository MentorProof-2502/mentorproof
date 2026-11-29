"""API-эндпоинты каталога категорий и навыков."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.catalog import (
    CategoryResponse,
    SkillListResponse,
    SkillResponse,
)
from app.services.catalog_service import (
    get_categories,
    get_category_by_id,
    get_skill_by_id,
    get_skills,
)

router = APIRouter(prefix="/api/v1", tags=["catalog"])


@router.get("/categories", response_model=list[CategoryResponse])
async def read_categories(db: AsyncSession = Depends(get_db)):
    """Получить список всех доступных категорий."""
    return await get_categories(db)


@router.get(
    "/categories/{categoryId}",
    response_model=CategoryResponse,
)
async def read_category(categoryId: UUID, db: AsyncSession = Depends(get_db)):
    """Получить категорию по идентификатору."""
    return await get_category_by_id(categoryId, db)


@router.get("/skills", response_model=SkillListResponse)
async def read_skills(
    categoryId: UUID | None = None,
    query: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    cursor: UUID | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Получить список навыков с фильтрацией и пагинацией."""
    return await get_skills(
        db=db,
        category_id=categoryId,
        query=query,
        limit=limit,
        cursor=cursor,
    )


@router.get(
    "/skills/{skillId}",
    response_model=SkillResponse,
)
async def read_skill(skillId: UUID, db: AsyncSession = Depends(get_db)):
    """Получить навык по идентификатору."""
    return await get_skill_by_id(skillId, db)
