
import os
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


# Корневая папка проекта MentorProof
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"


def load_database_url() -> str:
    """Читает DATABASE_URL из окружения или локального .env."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url

    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("DATABASE_URL="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")

    raise RuntimeError(
        "DATABASE_URL не задан. Настройте переменную в .env."
    )


DATABASE_URL = load_database_url()

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Базовый класс для будущих моделей SQLAlchemy."""
    pass


def get_db() -> Generator[Session, None, None]:
    """Предоставляет сессию БД для FastAPI."""
    with SessionLocal() as session:
        yield session
