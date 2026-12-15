"""Database package exports for CTIN Smart WiFi V1.0 PoC."""

from app.db.base import Base
from app.db.models import (
    AuditEvent,
    AuditEventType,
    DeploymentSite,
    PortalSession,
    Project,
    SessionStatus,
)
from app.db.repositories import (
    AtomicTransitionResult,
    PortalRepository,
    TransitionOutcome,
)
from app.db.seed import seed_demo_data
from app.db.session import create_engine_from_url, create_session_factory, init_db_tables
from app.db.state_machine import (
    ALLOWED_TRANSITIONS,
    InvalidStateTransitionError,
    assert_valid_transition,
    build_atomic_expire_init_stmt,
    build_atomic_init_transition_stmt,
    is_valid_transition,
)

__all__ = [
    "ALLOWED_TRANSITIONS",
    "AtomicTransitionResult",
    "AuditEvent",
    "AuditEventType",
    "Base",
    "DeploymentSite",
    "InvalidStateTransitionError",
    "PortalRepository",
    "PortalSession",
    "Project",
    "SessionStatus",
    "TransitionOutcome",
    "assert_valid_transition",
    "build_atomic_expire_init_stmt",
    "build_atomic_init_transition_stmt",
    "create_engine_from_url",
    "create_session_factory",
    "init_db_tables",
    "is_valid_transition",
    "seed_demo_data",
]
