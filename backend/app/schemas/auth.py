"""Schemas for registration."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    displayName: str = Field(min_length=1, max_length=50)
    acceptedTerms: bool

    @field_validator("acceptedTerms")
    @classmethod
    def terms_must_be_accepted(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Необходимо принять условия")
        return value


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    displayName: str
    status: str
    createdAt: datetime


class RegisterResponse(BaseModel):
    user: UserResponse