"""Same-origin session cookies and server-side authorization grants."""

import re
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from secrets import token_urlsafe
from typing import Protocol

from fastapi import HTTPException, Request, Response, status

from api.config import AppConfig, RequestClock

COOKIE_NAME = "scheduling_session"
COOKIE_PATH = "/api"
_TOKEN_FORMAT = re.compile(r"[A-Za-z0-9_-]{43}")
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


@dataclass(frozen=True)
class SessionGrant:
    """Bind one permission to one opaque resource until expiry."""

    scope: str
    resource_ref: str
    expires_at: datetime

    def allows(self, scope: str, resource_ref: str) -> bool:
        """Match both the operation and the resource on a resolved grant."""
        return self.scope == scope and self.resource_ref == resource_ref


class SessionStore(Protocol):
    """Persist grants server-side using only digests of browser handles."""

    async def save(self, digest: str, grant: SessionGrant) -> None:
        """Persist a new grant for the given handle digest."""

    async def find(self, digest: str) -> SessionGrant | None:
        """Fetch the grant associated with the given handle digest."""


async def require_same_origin(request: Request, settings: AppConfig) -> None:
    """Reject cross-origin requests and require Origin for unsafe methods."""
    configured = settings.public_origin
    origin = request.headers.get("origin")
    site = request.headers.get("sec-fetch-site")
    if (
        configured is None
        or site not in {None, "same-origin", "none"}
        or (origin is None and request.method not in _SAFE_METHODS)
        or (origin is not None and origin != str(configured).rstrip("/"))
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Same-origin request required.",
        )


def _session_store(request: Request) -> SessionStore:
    store: SessionStore | None = request.app.state.session_store
    if store is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Session storage unavailable.",
        )
    return store


async def issue_session(
    request: Request,
    response: Response,
    settings: AppConfig,
    clock: RequestClock,
    grant: SessionGrant,
) -> None:
    """Set a fresh opaque cookie after an approved server-side grant."""
    await require_same_origin(request, settings)
    if request.method in _SAFE_METHODS:
        raise HTTPException(status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
    max_age = int((grant.expires_at - clock()).total_seconds())
    if max_age <= 0:
        raise ValueError("Cannot issue an expired session grant.")

    handle = token_urlsafe(32)
    await _session_store(request).save(sha256(handle.encode()).hexdigest(), grant)
    origin = settings.public_origin
    response.set_cookie(
        key=COOKIE_NAME,
        value=handle,
        path=COOKIE_PATH,
        max_age=max_age,
        secure=origin is None or origin.scheme == "https",
        httponly=True,
        samesite="strict",
    )
    response.headers["Cache-Control"] = "no-store"


async def get_scoped_session(
    request: Request, settings: AppConfig, clock: RequestClock,
) -> SessionGrant:
    """Resolve an unexpired grant for a same-origin session request."""
    await require_same_origin(request, settings)
    handle = request.cookies.get(COOKIE_NAME)
    if handle is not None and _TOKEN_FORMAT.fullmatch(handle):
        digest = sha256(handle.encode()).hexdigest()
        grant = await _session_store(request).find(digest)
        if grant is not None and grant.expires_at > clock():
            return grant
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Valid session required.",
    )
