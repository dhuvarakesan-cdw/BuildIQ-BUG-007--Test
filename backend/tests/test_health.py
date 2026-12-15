"""Unit coverage for the API liveness contract."""

from httpx import ASGITransport, AsyncClient
from pytest import MonkeyPatch, fail, mark

from api.config import AppSettings
from api.integrations.vendor import VendorAdapter, get_vendor
from api.main import app, create_app


@mark.anyio
@mark.parametrize("anyio_backend", ["asyncio"])
async def test_deployed_app_exposes_health(anyio_backend: str) -> None:
    """Verify the public liveness contract on the deployed ASGI app."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        response = await client.get("/api/health")

    if response.status_code != 200:
        fail(f"Expected HTTP 200, got {response.status_code}.")
    if response.headers.get("content-type") != "application/json":
        fail("Health must return an application/json response.")
    if response.json() != {"status": "ok"}:
        fail("Health did not return the documented status body.")


@mark.anyio
@mark.parametrize("anyio_backend", ["asyncio"])
async def test_health_does_not_resolve_vendor(
    anyio_backend: str, monkeypatch: MonkeyPatch,
) -> None:
    """099762c95233469883cf53e60c079ea4 / TASK-001 / AC-001.

    Verify startup and health work without resolving a vendor adapter.
    """
    async def deny_connection() -> VendorAdapter:
        fail("Startup and health must not construct a vendor adapter.")

    async def deny_vendor() -> VendorAdapter:
        fail("Startup and health must not resolve the vendor.")

    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    application = create_app(
        AppSettings(
            environment="production", vendor_mode="live", public_origin=None,
        ),
        vendor_factory=deny_connection,
    )
    application.dependency_overrides[get_vendor] = deny_vendor
    try:
        async with (
            application.router.lifespan_context(application),
            AsyncClient(
                transport=ASGITransport(app=application),
                base_url="http://test",
            ) as client,
        ):
            response = await client.get("/api/health")
            if response.status_code != 200:
                fail(f"Expected HTTP 200, got {response.status_code}.")
            if response.json() != {"status": "ok"}:
                fail("Health did not return the documented status body.")
    finally:
        application.dependency_overrides.clear()
