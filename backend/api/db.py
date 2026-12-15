"""Asynchronous operational persistence shared by API and worker."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Request
from sqlalchemy import MetaData
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from api.config import DatabaseSettings

logger = logging.getLogger(__name__)

metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    },
)


def database_url(settings: DatabaseSettings) -> URL:
    """Use PostgreSQL when configured, otherwise use a local SQLite file."""
    configured = settings.database_url
    raw_url = configured.get_secret_value().strip() if configured else ""
    if not raw_url:
        logger.warning(
            "DATABASE_URL is unset or blank; using local SQLite. "
            "Configure managed PostgreSQL for shared operational state."
        )
        local_file = Path(__file__).resolve().parents[1] / "operational.sqlite3"
        return URL.create("sqlite+aiosqlite", database=str(local_file))

    try:
        url = make_url(raw_url)
    except ArgumentError:
        raise ValueError("Invalid database URL.") from None

    if url.drivername in {"postgres", "postgresql"}:
        return url.set(drivername="postgresql+psycopg")
    if url.drivername == "sqlite":
        return url.set(drivername="sqlite+aiosqlite")
    if url.drivername not in {"postgresql+psycopg", "sqlite+aiosqlite"}:
        raise ValueError("Use PostgreSQL/psycopg or SQLite/aiosqlite.")
    return url


def build_engine(settings: DatabaseSettings) -> AsyncEngine:
    """Construct an async engine without opening a database connection."""
    return create_async_engine(
        database_url(settings), hide_parameters=True, pool_pre_ping=True,
    )


@asynccontextmanager
async def session_factory() -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    """Own and dispose of the database engine for a process."""
    engine = build_engine(DatabaseSettings())
    try:
        yield async_sessionmaker(engine, expire_on_commit=False)
    finally:
        await engine.dispose()


async def get_session_factory(
    request: Request,
) -> async_sessionmaker[AsyncSession]:
    """Provide the API process's async transaction factory."""
    return request.app.state.session_factory


@asynccontextmanager
async def transaction(
    sessions: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Commit on success, or roll back on failure, and close the session."""
    async with sessions.begin() as session:
        yield session
