"""Application configuration and safe environment validation (WBS 1.2)."""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_PREFIXES = (
    "replace_with_",
    "your_",
    "changeme",
    "placeholder",
)
_PLACEHOLDER_DB_MARKERS = (
    "username:password@",
    "replace_with_",
)


def is_secret_configured(secret: Optional[SecretStr], *, is_database_url: bool = False) -> bool:
    """Return True if a secret is set to a non-empty, non-placeholder value."""
    if secret is None:
        return False
    raw = secret.get_secret_value().strip()
    if not raw:
        return False
    lowered = raw.lower()
    if any(lowered.startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES):
        return False
    if is_database_url and any(marker in lowered for marker in _PLACEHOLDER_DB_MARKERS):
        return False
    return True


class EnvironmentReport(BaseModel):
    """Safe, secret-free summary of environment configuration state."""

    app_name: str
    app_env: str
    credentials: dict[str, bool] = Field(default_factory=dict)
    configured_services: list[str] = Field(default_factory=list)
    missing_services: list[str] = Field(default_factory=list)
    ready_for_live_calls: bool = False


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "TripMate AI"
    app_env: str = "development"
    app_debug: bool = False
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    log_level: str = "INFO"

    groq_api_key: Optional[SecretStr] = None
    aviationstack_api_key: Optional[SecretStr] = None
    tavily_api_key: Optional[SecretStr] = None

    database_url: Optional[SecretStr] = None
    database_connect_timeout: int = Field(default=5, ge=1, le=60)

    def get_database_url(self) -> Optional[str]:
        """Return the raw database URL if configured, otherwise None."""
        if not is_secret_configured(self.database_url, is_database_url=True):
            return None
        assert self.database_url is not None
        return self.database_url.get_secret_value().strip()

    def get_credential_status(self) -> dict[str, bool]:
        """Return boolean presence flags for external credentials without exposing values."""
        return {
            "groq": is_secret_configured(self.groq_api_key),
            "aviationstack": is_secret_configured(self.aviationstack_api_key),
            "tavily": is_secret_configured(self.tavily_api_key),
            "database": is_secret_configured(self.database_url, is_database_url=True),
        }

    def validate_environment(self) -> EnvironmentReport:
        """Build a secret-free validation report for startup and diagnostics."""
        creds = self.get_credential_status()
        configured = [name for name, present in creds.items() if present]
        missing = [name for name, present in creds.items() if not present]
        return EnvironmentReport(
            app_name=self.app_name,
            app_env=self.app_env,
            credentials=creds,
            configured_services=configured,
            missing_services=missing,
            ready_for_live_calls=all(creds.values()),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
