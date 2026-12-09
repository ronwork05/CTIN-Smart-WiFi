"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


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
    mac_hash_secret: str = "dev-only-insecure-salt-change-me"
    log_level: str = "INFO"
    auto_init_db: bool = True
    auto_seed_demo_data: bool = True


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
