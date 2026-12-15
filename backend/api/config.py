"""Runtime settings and injectable UTC clock."""

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Annotated, Literal, Self

from fastapi import Depends, Request
from pydantic import AnyHttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Clock = Callable[[], datetime]


class AppSettings(BaseSettings):
    """Configure the application without enabling fixtures by default."""

    model_config = SettingsConfigDict(
        env_prefix="APP_", hide_input_in_errors=True,
    )

    environment: Literal["production", "staging", "preview", "test"] = (
        "production"
    )
    vendor_mode: Literal["live", "synthetic"] = "live"
    public_origin: AnyHttpUrl | None = None
    enable_docs: bool = False

    @model_validator(mode="after")
    def validate_boundaries(self) -> Self:
        """Reject synthetic mode outside isolation and unsafe origins."""
        isolated = self.environment in {"preview", "test"}
        if self.vendor_mode == "synthetic" and not isolated:
            raise ValueError("Synthetic mode requires preview or test.")

        origin = self.public_origin
        if origin is not None:
            if (
                origin.path not in {None, "/"}
                or origin.username is not None
                or origin.password is not None
                or origin.query is not None
                or origin.fragment is not None
            ):
                raise ValueError("Configure a bare public origin.")
            if origin.scheme != "https" and not (
                isolated and origin.host in {"localhost", "127.0.0.1", "[::1]"}
            ):
                raise ValueError("The public origin must use HTTPS.")
        return self


class DatabaseSettings(BaseSettings):
    """Read an optional operational database URL from the environment."""

    model_config = SettingsConfigDict(hide_input_in_errors=True)

    database_url: SecretStr | None = None


def utc_now() -> datetime:
    """Return the current timezone-aware UTC instant."""
    return datetime.now(UTC)


async def get_clock() -> Clock:
    """Provide a replaceable clock without capturing the current time."""
    return utc_now


async def get_app_settings(request: Request) -> AppSettings:
    """Return the settings for this application instance."""
    return request.app.state.settings


AppConfig = Annotated[AppSettings, Depends(get_app_settings)]
RequestClock = Annotated[Clock, Depends(get_clock)]
