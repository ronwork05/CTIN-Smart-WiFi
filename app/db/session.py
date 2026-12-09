"""SQLAlchemy engine and session factory helpers."""

from __future__ import annotations

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base


def create_engine_from_url(database_url: str) -> Engine:
    """Create a SQLAlchemy Engine tuned for PostgreSQL or local SQLite."""
    if database_url.startswith("sqlite"):
        return create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )
    return create_engine(database_url, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Return a sessionmaker bound to the given engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def init_db_tables(engine: Engine) -> None:
    """Create schema tables if they do not yet exist (PoC convenience)."""
    Base.metadata.create_all(bind=engine)
