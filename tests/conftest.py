"""Shared pytest fixtures for CTIN Smart WiFi V1.0 PoC tests."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.registry import AdapterRegistry, build_default_registry
from app.config import Settings
from app.db.seed import seed_demo_data
from app.db.session import create_engine_from_url, create_session_factory, init_db_tables
from app.main import create_app


@pytest.fixture()
def test_settings(tmp_path: Path) -> Settings:
    db_file = tmp_path / "poc_test.db"
    return Settings(
        app_env="test",
        default_vendor="mock",
        enable_mock_ap_endpoint=True,
        database_url=f"sqlite:///{db_file.as_posix()}",
        mac_hash_secret="unit-test-hmac-secret",
        log_level="INFO",
        auto_init_db=True,
        auto_seed_demo_data=True,
    )


@pytest.fixture()
def app_factory(test_settings: Settings) -> Callable[..., object]:
    def _build(
        *,
        settings: Settings | None = None,
        registry: AdapterRegistry | None = None,
    ):
        cfg = settings or test_settings
        engine = create_engine_from_url(cfg.database_url)
        init_db_tables(engine)
        session_factory = create_session_factory(engine)
        with session_factory() as db:
            seed_demo_data(db)
        return create_app(
            settings=cfg,
            engine=engine,
            adapter_registry=registry or build_default_registry(),
        )

    return _build


@pytest.fixture()
def app_instance(app_factory):
    return app_factory()


@pytest.fixture()
def client(app_instance) -> TestClient:
    with TestClient(app_instance) as test_client:
        yield test_client


@pytest.fixture()
def db_engine(tmp_path: Path) -> Engine:
    db_file = tmp_path / "poc_core_test.db"
    engine = create_engine_from_url(f"sqlite:///{db_file.as_posix()}")
    init_db_tables(engine)
    session_factory = create_session_factory(engine)
    with session_factory() as db:
        seed_demo_data(db)
    return engine


@pytest.fixture()
def session_factory(db_engine: Engine) -> sessionmaker[Session]:
    return create_session_factory(db_engine)


@pytest.fixture()
def db_session(session_factory: sessionmaker[Session]) -> Session:
    with session_factory() as db:
        yield db


@pytest.fixture()
def adapter_registry() -> AdapterRegistry:
    return build_default_registry()


def extract_session_token(html_body: str) -> str:
    match = re.search(r'name="session_token"\s+value="([^"]+)"', html_body)
    assert match is not None, "Expected hidden session_token input in portal HTML"
    return match.group(1)
