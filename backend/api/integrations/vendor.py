"""Server-side integration boundary for EXT-001 and EXT-002."""

from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from api.config import AppConfig


class VendorAdapter:
    """Base for adapters once vendor operation contracts are confirmed."""


class SyntheticVendorAdapter(VendorAdapter):
    """Base for isolated synthetic adapters; defines no vendor behavior."""


VendorFactory = Callable[[], Awaitable[VendorAdapter]]


async def get_vendor(request: Request, settings: AppConfig) -> VendorAdapter:
    """Resolve a vendor lazily; never substitute fixtures for live mode."""
    factory: VendorFactory | None = request.app.state.vendor_factory
    if factory is None and settings.vendor_mode == "synthetic":
        return SyntheticVendorAdapter()
    if factory is not None:
        adapter = await factory()
        if isinstance(adapter, SyntheticVendorAdapter) == (
            settings.vendor_mode == "synthetic"
        ):
            return adapter
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Vendor integration unavailable.",
    )


Vendor = Annotated[VendorAdapter, Depends(get_vendor)]
