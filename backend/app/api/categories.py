"""API-эндпоинты каталога категорий и навыков."""

from uuid import UUID

from fastapi import APIRouter, Query

from app.schemas.catalog import CategoryResponse, SkillListResponse
from app.services.catalog_service import get_categories, get_skills


router = APIRouter(prefix="/api/v1", tags=["catalog"])


@router.get("/categories", response_model=list[CategoryResponse])
async def read_categories():
    """Получить список всех доступных категорий."""
    return await get_categories()


@router.get("/skills", response_model=SkillListResponse)
async def read_skills(
    categoryId: UUID | None = Query(default=None),
    query: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    cursor: UUID | None = Query(default=None),
):
    """Получить список навыков с фильтрацией и пагинацией."""
    return await get_skills(
        category_id=categoryId,
        query=query,
        limit=limit,
        cursor=cursor,
    )