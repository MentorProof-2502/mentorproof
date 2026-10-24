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


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[str, UserRecord] = {}

    def get_by_email(self, email: str) -> UserRecord | None:
        return self._users.get(email.lower())

    def create(self, email: str, password_hash: str, display_name: str) -> UserRecord:
        record = UserRecord(
            id=uuid4(),
            email=email.lower(),
            password_hash=password_hash,
            display_name=display_name,
            role="user",
            status="active",
            created_at=datetime.now(timezone.utc),
        )
        self._users[record.email] = record
        return record


user_repository = InMemoryUserRepository()