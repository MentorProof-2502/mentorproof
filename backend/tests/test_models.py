import os
from uuid import uuid4

# Обеспечиваем наличие тестового URL до импорта database.py, если локально нет .env
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://test_user:test_pass@localhost:5432/test_db",
)

from app.core.database import Base, TimestampMixin
from app.models import Category, Profile, SkillTag, User


def test_users_and_profiles_registered_in_metadata():
    """Проверка регистрации таблиц users и profiles в Base.metadata."""
    assert "users" in Base.metadata.tables
    assert "profiles" in Base.metadata.tables


def test_categories_and_skill_tags_registered_in_metadata():
    """Проверка регистрации таблиц categories и skill_tags в Base.metadata."""
    assert "categories" in Base.metadata.tables
    assert "skill_tags" in Base.metadata.tables


def test_models_inherit_timestamp_mixin():
    """Проверка наследования TimestampMixin моделями."""
    assert issubclass(User, TimestampMixin)
    assert issubclass(Profile, TimestampMixin)
    assert issubclass(Category, TimestampMixin)
    assert issubclass(SkillTag, TimestampMixin)
    for table_name in ("users", "profiles", "categories", "skill_tags"):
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


def test_category_model_columns_and_fk():
    """Проверка состава колонок и self-FK таблицы categories."""
    table = Base.metadata.tables["categories"]
    expected_columns = {
        "id",
        "name",
        "description",
        "parent_id",
        "created_at",
        "updated_at",
    }
    assert set(table.columns.keys()) == expected_columns
    assert table.c.id.primary_key is True
    assert table.c.name.nullable is False
    assert table.c.description.nullable is True
    assert table.c.parent_id.nullable is True
    assert table.c.parent_id.index is True
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False

    fks = list(table.c.parent_id.foreign_keys)
    assert len(fks) == 1
    assert fks[0].target_fullname == "categories.id"
    assert fks[0].ondelete == "SET NULL"


def test_skill_tag_model_columns_and_fk():
    """Проверка состава колонок, индексов и внешнего ключа таблицы skill_tags."""
    table = Base.metadata.tables["skill_tags"]
    expected_columns = {
        "id",
        "category_id",
        "name",
        "description",
        "status",
        "created_at",
        "updated_at",
    }
    assert set(table.columns.keys()) == expected_columns
    assert table.c.id.primary_key is True
    assert table.c.category_id.nullable is False
    assert table.c.category_id.index is True
    assert table.c.name.nullable is False
    assert table.c.name.unique is True
    assert table.c.name.index is True
    assert table.c.description.nullable is True
    assert table.c.status.nullable is False
    assert table.c.status.server_default is not None
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False

    fks = list(table.c.category_id.foreign_keys)
    assert len(fks) == 1
    assert fks[0].target_fullname == "categories.id"
    assert fks[0].ondelete == "CASCADE"


def test_category_and_skill_tag_relationships():
    """Проверка связей parent/children у Category и 1:N Category -> SkillTag в памяти."""
    root = Category(id=uuid4(), name="Программирование", description="Разработка ПО")
    child = Category(id=uuid4(), name="Backend", parent_id=root.id, parent=root)
    skill = SkillTag(
        id=uuid4(),
        category_id=root.id,
        name="Python",
        description="Язык Python",
        category=root,
    )

    assert child.parent is root
    assert child in root.children
    assert skill.category is root
    assert skill in root.skills
    assert skill.name == "Python"

