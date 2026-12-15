"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_ENVIRONMENTS: frozenset[str] = frozenset({"development", "dev", "local"})
DEFAULT_DEV_MAC_HASH_SECRET: str = "dev-only-insecure-salt-change-me"
INSECURE_MAC_HASH_SECRETS: frozenset[str] = frozenset({DEFAULT_DEV_MAC_HASH_SECRET})


def validate_mac_hash_secret(app_env: str, mac_hash_secret: str) -> None:
    """Fail closed when running outside dev with empty, default, or CHANGE_ME_* MAC_HASH_SECRET."""
    normalized_env = (app_env or "").strip().lower()
    if normalized_env in DEV_ENVIRONMENTS:
        return

    secret = (mac_hash_secret or "").strip()
    if not secret:
        raise ValueError(
            "MAC_HASH_SECRET must be set to a non-empty secret in non-development environments."
        )

    upper_secret = secret.upper()
    if (
        secret.lower() in INSECURE_MAC_HASH_SECRETS
        or upper_secret == "CHANGE_ME"
        or upper_secret.startswith("CHANGE_ME_")
    ):
        raise ValueError(
            "MAC_HASH_SECRET cannot use the default or placeholder value in non-development environments."
        )


class Settings(BaseSettings):
    """Runtime settings for CTIN Smart WiFi PoC."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    default_vendor: str = "mock"
    enable_mock_ap_endpoint: bool = True
    database_url: str = "sqlite:///./local_dev.db"
    mac_hash_secret: str = DEFAULT_DEV_MAC_HASH_SECRET
    log_level: str = "INFO"
    auto_init_db: bool = True
    auto_seed_demo_data: bool = True

    @model_validator(mode="after")
    def _validate_security_on_init(self) -> "Settings":
        self.validate_security_settings()
        return self

    def validate_security_settings(self) -> None:
        """Enforce Fail-Closed startup security invariants."""
        validate_mac_hash_secret(self.app_env, self.mac_hash_secret)


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
