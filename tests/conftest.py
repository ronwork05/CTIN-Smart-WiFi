"""Shared pytest fixtures for schema, atomic state machine, repository, and adapters."""

from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.registry import AdapterRegistry, build_default_registry
from app.db.seed import seed_demo_data
from app.db.session import create_engine_from_url, create_session_factory, init_db_tables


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
