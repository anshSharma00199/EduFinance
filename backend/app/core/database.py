from collections.abc import AsyncGenerator, Generator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


def _is_sqlite(url: str) -> bool:
    """Check if the database URL is for SQLite."""
    return url.startswith("sqlite")


# Type hints for conditionally created engines
engine: Engine | None = None
session_maker: sessionmaker[Session] | None = None
async_engine: AsyncEngine | None = None
async_session_maker: async_sessionmaker[AsyncSession] | None = None

if _is_sqlite(settings.DATABASE_URL):
    # Synchronous SQLite engine
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        connect_args={"check_same_thread": False},
    )
    session_maker = sessionmaker(
        engine,
        class_=Session,
        expire_on_commit=False,
        autoflush=False,
    )
else:
    # Asynchronous PostgreSQL engine
    async_engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )
    async_session_maker = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session - async for both SQLite and PostgreSQL."""
    if _is_sqlite(settings.DATABASE_URL):
        # For SQLite, we use aiosqlite which is async
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

        local_async_engine = create_async_engine(
            settings.DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://"),
            echo=settings.DEBUG,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
        )
        local_async_session = async_sessionmaker(
            local_async_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

        async with local_async_session() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
                await local_async_engine.dispose()
    else:
        # Async generator for PostgreSQL
        assert async_session_maker is not None
        async with async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Get database session context manager (sync only)."""
    if _is_sqlite(settings.DATABASE_URL):
        # For SQLite, use sync context manager
        assert session_maker is not None
        with session_maker() as session:
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise
            finally:
                session.close()
    else:
        # For PostgreSQL, this function shouldn't be used directly
        # Use get_db() async generator instead
        raise RuntimeError("Use get_db() async generator for PostgreSQL")


def init_db() -> None:
    """Initialize database - sync for SQLite, async for PostgreSQL."""
    if _is_sqlite(settings.DATABASE_URL):
        assert engine is not None
        Base.metadata.create_all(engine)
    else:
        import asyncio

        assert async_engine is not None

        async def _init_async() -> None:
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

        asyncio.run(_init_async())


def close_db() -> None:
    """Close database connections."""
    if _is_sqlite(settings.DATABASE_URL):
        assert engine is not None
        engine.dispose()
    else:
        import asyncio

        assert async_engine is not None
        asyncio.run(async_engine.dispose())
