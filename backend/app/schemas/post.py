"""Схемы публикаций."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PostCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    categoryId: UUID
    skillId: UUID | None = None
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class PostResponse(BaseModel):
    id: UUID
    authorId: UUID
    categoryId: UUID
    skillId: UUID | None
    title: str
    content: str
    status: str
    createdAt: datetime


class PostAuthorResponse(BaseModel):
    id: UUID
    displayName: str
    avatarUrl: str | None


class PostListItemResponse(BaseModel):
    id: UUID
    author: PostAuthorResponse
    categoryId: UUID
    skillId: UUID | None
    title: str
    content: str
    status: str
    commentsCount: int
    createdAt: datetime


class PostPageResponse(BaseModel):
    limit: int
    nextCursor: str | None


class PostListResponse(BaseModel):
    items: list[PostListItemResponse]
    page: PostPageResponse


class PostCategoryResponse(BaseModel):
    id: UUID
    name: str


class PostTagResponse(BaseModel):
    id: UUID
    name: str


class PostDetailResponse(PostListItemResponse):
    category: PostCategoryResponse | None
    tags: list[PostTagResponse]
    updatedAt: datetime
