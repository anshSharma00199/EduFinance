from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    pass


url = settings.DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://")
async_engine = create_async_engine(url, pool_pre_ping=True, hide_parameters=True)
async_session_maker = async_sessionmaker(async_engine, expire_on_commit=False)

if url.startswith("sqlite"):

    @event.listens_for(async_engine.sync_engine, "connect")
    def enable_foreign_keys(connection: Any, _record: Any) -> None:
        connection.execute("PRAGMA foreign_keys=ON")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    # Writes are committed explicitly by the route before returning success.
    async with async_session_maker() as session:
        yield session
