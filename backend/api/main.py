"""FastAPI entry point for the scheduling backend."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, status
from pydantic import BaseModel

from api.config import AppSettings
from api.db import session_factory
from api.integrations.vendor import VendorFactory
from api.session import SessionStore


class HealthResponse(BaseModel):
    """Represent the documented liveness response."""

    status: Literal["ok"] = "ok"


@asynccontextmanager
async def _lifespan(application: FastAPI) -> AsyncIterator[None]:
    async with session_factory() as sessions:
        application.state.session_factory = sessions
        yield


async def health() -> HealthResponse:
    """Report liveness without checking external dependencies."""
    return HealthResponse()


def create_app(
    settings: AppSettings | None = None,
    *,
    vendor_factory: VendorFactory | None = None,
    session_store: SessionStore | None = None,
) -> FastAPI:
    """Create an application with independently injectable boundaries."""
    config = settings if settings is not None else AppSettings()
    application = FastAPI(
        title="Scheduling API",
        lifespan=_lifespan,
        openapi_url="/openapi.json" if config.enable_docs else None,
        docs_url="/docs" if config.enable_docs else None,
        redoc_url=None,
    )
    application.state.settings = config
    application.state.vendor_factory = vendor_factory
    application.state.session_store = session_store
    application.add_api_route(
        "/api/health",
        health,
        methods=["GET"],
        response_model=HealthResponse,
        status_code=status.HTTP_200_OK,
        summary="Check API liveness",
        description="Returns OK without connecting to the vendor or database.",
        tags=["operations"],
    )
    return application


app = create_app()
