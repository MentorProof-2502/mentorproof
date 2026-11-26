"""Запросы и ответы API резюме."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter

ResumeStatus = Literal["draft", "published", "hidden"]
ResumeVisibility = Literal["private", "public"]

_http_url = TypeAdapter(HttpUrl)


def _validate_web_url(value: str) -> str:
    _http_url.validate_python(value)
    return value


WebUrl = Annotated[str, AfterValidator(_validate_web_url)]


class ResumeWrite(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    professional_title: str | None = Field(None, alias="professionalTitle", max_length=255)
    summary: str | None = None
    experience_description: str | None = Field(None, alias="experienceDescription")
    education: str | None = None
    portfolio_url: WebUrl | None = Field(None, alias="portfolioUrl")
    other_links: list[WebUrl] | None = Field(None, alias="otherLinks")
    job_preferences: str | None = Field(None, alias="jobPreferences")
    visibility: ResumeVisibility = "private"


class ResumeHardSkill(BaseModel):
    skillId: UUID
    skillName: str
    averageScore: float | None
    completedSessionsCount: int
    reviewsCount: int
    verified: bool


class ResumePlatformMetrics(BaseModel):
    softSkillsScore: float | None
    karma: int
    totalCompletedSessions: int
    uniqueLearnersCount: int
    hardSkills: list[ResumeHardSkill]


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    userId: UUID = Field(validation_alias="user_id")
    professionalTitle: str | None = Field(validation_alias="professional_title")
    summary: str | None
    experienceDescription: str | None = Field(validation_alias="experience_description")
    education: str | None
    portfolioUrl: str | None = Field(validation_alias="portfolio_url")
    otherLinks: list[str] | None = Field(validation_alias="other_links")
    jobPreferences: str | None = Field(validation_alias="job_preferences")
    status: ResumeStatus
    visibility: ResumeVisibility
    platformMetrics: ResumePlatformMetrics
    updatedAt: datetime = Field(validation_alias="updated_at")
