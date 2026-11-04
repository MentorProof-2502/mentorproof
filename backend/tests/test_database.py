import asyncio

from sqlalchemy import text

from app.core import database
from app.core.database import engine, AsyncSessionLocal


def test_database_connection():
    """Проверка подключения к PostgreSQL."""

    async def check():
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT current_database()")
            )
            database_name = result.scalar_one()

            assert isinstance(database_name, str)
            assert len(database_name) > 0

    async def check_and_dispose():
        try:
            await check()
        finally:
            await engine.dispose()

    asyncio.run(check_and_dispose())


def test_database_session():
    """Проверка запроса через асинхронную сессию."""

    async def check():
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                text("SELECT 1")
            )
            assert result.scalar_one() == 1

    async def check_and_dispose():
        try:
            await check()
        finally:
            await engine.dispose()

    asyncio.run(check_and_dispose())


def test_get_db_closes_session(monkeypatch):
    """Проверка закрытия сессии после использования."""

    class FakeSession:
        def __init__(self):
            self.closed = False

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            self.closed = True

        async def rollback(self):
            pass

        async def close(self):
            self.closed = True

    fake_session = FakeSession()

    monkeypatch.setattr(
        database,
        "AsyncSessionLocal",
        lambda: fake_session,
    )

    async def check():
        db_generator = database.get_db()

        session = await anext(db_generator)

        assert session is fake_session

        await db_generator.aclose()

        assert fake_session.closed

    asyncio.run(check())