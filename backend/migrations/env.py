"""Run Alembic against the same runtime database as the API and worker."""

import asyncio

from alembic import context
from sqlalchemy.engine import Connection

from api.config import DatabaseSettings
from api.db import build_engine, database_url, metadata


def run_offline(settings: DatabaseSettings) -> None:
    """Render migration SQL without connecting to the database."""
    context.configure(
        url=database_url(settings),
        target_metadata=metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations(connection: Connection) -> None:
    """Apply static migration revisions on the supplied connection."""
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_online(settings: DatabaseSettings) -> None:
    """Open and dispose of the async connection used by Alembic."""
    engine = build_engine(settings)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(run_migrations)
    finally:
        await engine.dispose()


settings = DatabaseSettings()
if context.is_offline_mode():
    run_offline(settings)
else:
    asyncio.run(run_online(settings))
