"""Схемы заявок на экспертное подтверждение навыков."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

VerificationStatus = Literal["pending", "verified", "rejected", "revoked"]


class VerificationApplication(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    comment: str = Field(min_length=1, max_length=5000)


class VerificationDecision(VerificationApplication):
    decision: Literal["verified", "rejected"]
    expiresAt: AwareDatetime | None = None


class VerificationCreated(BaseModel):
    id: UUID
    userId: UUID
    skillId: UUID
    status: Literal["pending"]
    createdAt: datetime


class VerificationResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    userId: UUID = Field(validation_alias="user_id")
    skillId: UUID = Field(validation_alias="skill_tag_id")
    expertId: UUID | None = Field(validation_alias="expert_id")
    status: VerificationStatus
    verifiedAt: datetime | None = Field(validation_alias="verified_at")
    expiresAt: datetime | None = Field(validation_alias="expires_at")


class VerificationQueueItem(VerificationResult):
    skillName: str
    comment: str | None
    decisionComment: str | None = Field(validation_alias="decision_comment")
    createdAt: datetime = Field(validation_alias="created_at")


class VerificationPage(BaseModel):
    limit: int
    nextCursor: UUID | None


class VerificationQueue(BaseModel):
    items: list[VerificationQueueItem]
    page: VerificationPage


class VerifiedSkill(BaseModel):
    skillId: UUID
    skillName: str
    status: Literal["verified"] = "verified"
    verifiedAt: datetime
    expiresAt: datetime | None


class VerifiedSkillsResponse(BaseModel):
    items: list[VerifiedSkill]
