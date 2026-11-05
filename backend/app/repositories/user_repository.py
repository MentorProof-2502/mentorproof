"""Temporary in-memory user storage. To be replaced with PostgreSQL."""

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class UserRecord:
    id: UUID
    email: str
    password_hash: str
    display_name: str
    role: str
    status: str
    created_at: datetime
    updated_at: datetime | None = None
    avatar_url: str | None = None
    bio: str | None = None
    location: str | None = None


# TODO(BACKEND-2): temporary in-memory storage. Replace with a PostgreSQL
# repository once the DB and models (User, Profile) are ready.
class InMemoryUserRepository:
    def __init__(self) -> None:
        self._by_email: dict[str, UserRecord] = {}
        self._by_id: dict[UUID, UserRecord] = {}

    async def get_by_email(self, email: str) -> UserRecord | None:
        return self._by_email.get(email.lower())

    async def get_by_id(self, user_id: UUID) -> UserRecord | None:
        return self._by_id.get(user_id)

    async def update_profile(
        self,
        user_id: UUID,
        updates: dict[str, str | None],
    ) -> UserRecord | None:
        user = self._by_id.get(user_id)
        if user is None:
            return None

        field_mapping = {
            "displayName": "display_name",
            "avatarUrl": "avatar_url",
            "bio": "bio",
            "location": "location",
        }

        for field, value in updates.items():
            setattr(user, field_mapping[field], value)

        user.updated_at = datetime.now(timezone.utc)

        return user

    async def create(self, email: str, password_hash: str, display_name: str) -> UserRecord:
        record = UserRecord(
            id=uuid4(),
            email=email.lower(),
            password_hash=password_hash,
            display_name=display_name,
            role="user",
            status="active",
            created_at=datetime.now(timezone.utc),
        )
        self._by_email[record.email] = record
        self._by_id[record.id] = record
        return record


user_repository = InMemoryUserRepository()
