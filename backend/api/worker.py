"""Separate process entry point for durable operational work."""

import asyncio
import signal
from collections.abc import Awaitable, Callable

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.config import Clock, utc_now
from api.db import session_factory

WorkLoop = Callable[
    [async_sessionmaker[AsyncSession], Clock, asyncio.Event], Awaitable[None]
]


async def run_worker(
    stop: asyncio.Event,
    *,
    clock: Clock = utc_now,
    work_loop: WorkLoop | None = None,
) -> None:
    """Run the registered job loop, or wait idle until shutdown."""
    async with session_factory() as sessions:
        if work_loop is None:
            await stop.wait()
        else:
            await work_loop(sessions, clock, stop)


async def _serve() -> None:
    loop = asyncio.get_running_loop()
    stop = asyncio.Event()
    shutdown_signals = (signal.SIGINT, signal.SIGTERM)
    for signum in shutdown_signals:
        loop.add_signal_handler(signum, stop.set)
    try:
        await run_worker(stop)
    finally:
        for signum in shutdown_signals:
            loop.remove_signal_handler(signum)


def main() -> None:
    """Start the worker independently of the HTTP process."""
    asyncio.run(_serve())


if __name__ == "__main__":
    main()
