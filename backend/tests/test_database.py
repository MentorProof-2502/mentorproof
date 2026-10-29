
import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import engine, SessionLocal, get_db


def test_database_connection():
    """Проверка подключения к PostgreSQL."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        ).scalar()

    assert isinstance(result, str) and len(result) > 0


def test_database_session():
    """Проверка выполнения запроса через сессию."""
    with SessionLocal() as session:
        result = session.execute(
            text("SELECT 1")
        ).scalar()

    assert result == 1


def test_get_db_closes_session(monkeypatch):
    """Проверка закрытия сессии после использования."""
    from unittest.mock import MagicMock
    from app.core import database

    mock_session = MagicMock(spec=Session)
    mock_session.__enter__.return_value = mock_session

    mock_session_factory = MagicMock(return_value=mock_session)
    monkeypatch.setattr(
        database, "SessionLocal", mock_session_factory
    )

    db_generator = database.get_db()
    session = next(db_generator)

    assert session is mock_session

    db_generator.close()

    mock_session.__exit__.assert_called_once()
