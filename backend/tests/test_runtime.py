"""Exercise the backend's runtime boundaries without external services."""

import asyncio
from datetime import UTC, datetime, timedelta
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException, Request, Response
from sqlalchemy import text

from api.config import AppSettings, DatabaseSettings
from api.db import database_url, transaction
from api.integrations.vendor import (
    SyntheticVendorAdapter,
    VendorAdapter,
    get_vendor,
)
from api.main import create_app
from api.session import (
    SessionGrant,
    SessionStore,
    get_scoped_session,
    issue_session,
)
from api.worker import run_worker


class DatabaseTests(TestCase):
    """Verify database selection without reaching a PostgreSQL server."""

    def test_blank_url_selects_sqlite_and_logs_fallback(self) -> None:
        """Report fallback without logging secret configuration values."""
        with self.assertLogs("api.db", level="WARNING") as logs:
            url = database_url(DatabaseSettings(database_url=" "))

        self.assertEqual(url.drivername, "sqlite+aiosqlite")
        self.assertIn("using local SQLite", logs.output[0])

    def test_postgresql_url_preserves_runtime_connection_details(self) -> None:
        """Normalize the driver without altering the host or database."""
        settings = DatabaseSettings(
            database_url="postgresql://db.example.invalid/operations",
        )
        url = database_url(settings)
        self.assertEqual(url.drivername, "postgresql+psycopg")
        self.assertEqual(url.host, "db.example.invalid")
        self.assertEqual(url.database, "operations")

    def test_invalid_url_fails_instead_of_falling_back(self) -> None:
        """Reject malformed explicit configuration."""
        with self.assertRaisesRegex(ValueError, "Invalid database URL"):
            database_url(DatabaseSettings(database_url="not-a-url"))


class RuntimeTests(IsolatedAsyncioTestCase):
    """Verify the integration, session, and worker seams."""

    async def test_live_vendor_awaits_factory(self) -> None:
        """Return exactly the adapter produced by the async factory."""
        config = AppSettings(
            environment="production", vendor_mode="live", public_origin=None,
        )
        adapter = VendorAdapter()
        factory = AsyncMock(return_value=adapter)
        application = create_app(config, vendor_factory=factory)
        request = Request({"type": "http", "app": application})

        self.assertIs(await get_vendor(request, config), adapter)
        factory.assert_awaited_once_with()

    async def test_live_vendor_rejects_synthetic_factory_result(self) -> None:
        """Do not fall back to a fixture in live mode."""
        config = AppSettings(
            environment="production", vendor_mode="live", public_origin=None,
        )
        factory = AsyncMock(return_value=SyntheticVendorAdapter())
        application = create_app(config, vendor_factory=factory)
        request = Request({"type": "http", "app": application})

        with self.assertRaises(HTTPException) as raised:
            await get_vendor(request, config)
        self.assertEqual(raised.exception.status_code, 503)

    async def test_worker_supplies_usable_transaction_factory(self) -> None:
        """Run a registered work loop with an isolated database."""
        stop = asyncio.Event()

        async def work(sessions, clock, stop_signal):
            self.assertEqual(clock(), self.now())
            async with transaction(sessions) as session:
                result = await session.scalar(text("SELECT 1"))
                self.assertEqual(result, 1)
            stop_signal.set()

        with patch.dict("os.environ", {"DATABASE_URL": "sqlite:///:memory:"}):
            await run_worker(stop, clock=self.now, work_loop=work)

        self.assertTrue(stop.is_set())

    async def test_same_origin_session_resolves_server_side_grant(self) -> None:
        """Resolve a grant with the digest of the issued cookie handle."""
        origin = "https://schedule.example.invalid"
        config = AppSettings(
            environment="production", vendor_mode="live", public_origin=origin,
        )
        store = AsyncMock(spec=SessionStore)
        application = create_app(config, session_store=store)
        grant = SessionGrant("book", "slot", self.now() + timedelta(minutes=1))
        store.find.return_value = grant
        request_scope = {
            "type": "http",
            "method": "POST",
            "app": application,
            "headers": [(b"origin", origin.encode())],
        }
        request = Request(request_scope)
        response = Response()

        await issue_session(request, response, config, self.now, grant)

        cookie = response.headers["set-cookie"].split(";", 1)[0]
        request_scope["headers"].append((b"cookie", cookie.encode()))
        resolved = await get_scoped_session(
            Request(request_scope), config, self.now,
        )

        digest, saved_grant = store.save.await_args.args
        self.assertNotEqual(digest, cookie.partition("=")[2])
        self.assertIs(saved_grant, grant)
        store.find.assert_awaited_once_with(digest)
        self.assertTrue(resolved.allows("book", "slot"))

    @staticmethod
    def now() -> datetime:
        """Return the fixed instant for session issue and resolution."""
        return datetime(2026, 1, 1, tzinfo=UTC)
