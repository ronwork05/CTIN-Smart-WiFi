"""Tests for Fail-Closed runtime security validation of MAC_HASH_SECRET."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.config import DEFAULT_DEV_MAC_HASH_SECRET, Settings, validate_mac_hash_secret
from app.main import create_app


@pytest.mark.parametrize("dev_env", ["development", "dev", "local", " DEVELOPMENT "])
@pytest.mark.parametrize(
    "dev_secret",
    [
        DEFAULT_DEV_MAC_HASH_SECRET,
        "CHANGE_ME_LOCAL_HMAC_SECRET",
        "",
    ],
)
def test_dev_environments_allow_default_or_placeholder_secret(
    dev_env: str, dev_secret: str
) -> None:
    cfg = Settings(
        app_env=dev_env,
        mac_hash_secret=dev_secret,
        database_url="sqlite:///:memory:",
    )
    cfg.validate_security_settings()


@pytest.mark.parametrize("non_dev_env", ["staging", "production", "prod", "lab", "test"])
@pytest.mark.parametrize(
    "bad_secret",
    [
        "",
        "   ",
        DEFAULT_DEV_MAC_HASH_SECRET,
        "CHANGE_ME_LOCAL_HMAC_SECRET",
        "change_me_prod",
        "CHANGE_ME",
    ],
)
def test_non_dev_environments_fail_closed_on_missing_default_or_placeholder_secret(
    non_dev_env: str, bad_secret: str
) -> None:
    with pytest.raises(ValueError) as val_exc:
        validate_mac_hash_secret(non_dev_env, bad_secret)
    if bad_secret.strip():
        assert bad_secret not in str(val_exc.value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(
            app_env=non_dev_env,
            mac_hash_secret=bad_secret,
            database_url="sqlite:///:memory:",
        )
    if bad_secret.strip():
        for err in exc_info.value.errors(include_input=False):
            assert bad_secret not in err["msg"]


def test_create_app_fails_fast_if_mutated_settings_become_insecure(tmp_path) -> None:
    db_file = tmp_path / "fail_closed_startup.db"
    cfg = Settings(
        app_env="lab",
        mac_hash_secret="valid-lab-hmac-secret-01",
        database_url=f"sqlite:///{db_file.as_posix()}",
    )
    # Simulate runtime tampering or post-init override before startup
    cfg.mac_hash_secret = "CHANGE_ME_TAMPERED"
    with pytest.raises(ValueError):
        create_app(settings=cfg)


@pytest.mark.parametrize("non_dev_env", ["staging", "production", "lab"])
def test_non_dev_environment_boots_cleanly_with_valid_secret(
    tmp_path, non_dev_env: str
) -> None:
    db_file = tmp_path / f"{non_dev_env}.db"
    cfg = Settings(
        app_env=non_dev_env,
        mac_hash_secret="strong-verified-secret-key-01",
        database_url=f"sqlite:///{db_file.as_posix()}",
    )
    application = create_app(settings=cfg)
    assert application.state.settings.app_env == non_dev_env
