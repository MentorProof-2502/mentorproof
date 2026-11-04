import os
from uuid import uuid4

# Обеспечиваем наличие тестового URL до импорта database.py, если локально нет .env
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://test_user:test_pass@localhost:5432/test_db",
)

from app.core.database import Base, TimestampMixin  # noqa: E402
from app.models import Profile, User  # noqa: E402


def test_users_and_profiles_registered_in_metadata():
    """Проверка регистрации таблиц users и profiles в Base.metadata."""
    assert "users" in Base.metadata.tables
    assert "profiles" in Base.metadata.tables


def test_models_inherit_timestamp_mixin():
    """Проверка наследования TimestampMixin моделями User и Profile."""
    assert issubclass(User, TimestampMixin)
    assert issubclass(Profile, TimestampMixin)
    for table_name in ("users", "profiles"):
        table = Base.metadata.tables[table_name]
        assert table.c.created_at.nullable is False
        assert table.c.updated_at.nullable is False
        assert table.c.created_at.server_default is not None
        assert table.c.updated_at.server_default is not None
        assert table.c.updated_at.onupdate is not None
        assert callable(table.c.created_at.default.arg)
        assert callable(table.c.updated_at.default.arg)


def test_user_model_columns():
    """Проверка состава и ограничений колонок таблицы users."""
    table = Base.metadata.tables["users"]
    expected_columns = {
        "id",
        "email",
        "password_hash",
        "role",
        "status",
        "created_at",
        "updated_at",
    }
    assert set(table.columns.keys()) == expected_columns
    assert table.c.id.primary_key is True
    assert table.c.email.nullable is False
    assert table.c.email.unique is True
    assert table.c.password_hash.nullable is False
    assert table.c.role.nullable is False
    assert table.c.status.nullable is False
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False


def test_profile_model_columns_and_fk():
    """Проверка состава колонок и внешнего ключа таблицы profiles."""
    table = Base.metadata.tables["profiles"]
    expected_columns = {
        "id",
        "user_id",
        "display_name",
        "avatar_url",
        "bio",
        "location",
        "created_at",
        "updated_at",
    }
    assert set(table.columns.keys()) == expected_columns
    assert table.c.id.primary_key is True
    assert table.c.user_id.nullable is False
    assert table.c.user_id.unique is True
    assert table.c.display_name.nullable is False
    assert table.c.avatar_url.nullable is True
    assert table.c.bio.nullable is True
    assert table.c.location.nullable is True
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False

    fks = list(table.c.user_id.foreign_keys)
    assert len(fks) == 1
    assert fks[0].target_fullname == "users.id"
    assert fks[0].ondelete == "CASCADE"


def test_user_profile_one_to_one_relationship():
    """Проверка двусторонней связи 1:1 между User и Profile в памяти."""
    user = User(
        id=uuid4(),
        email="mentor@example.com",
        password_hash="hashed_secret",
    )
    profile = Profile(
        id=uuid4(),
        user_id=user.id,
        display_name="Иван Ментор",
        bio="Backend developer",
        location="Москва",
        user=user,
    )

    assert user.profile is profile
    assert profile.user is user
    assert profile.display_name == "Иван Ментор"

