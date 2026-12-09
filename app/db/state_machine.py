"""Portal session state machine rules and atomic SQL transition builder."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Mapping

from sqlalchemy import Update, func, update

from app.db.models import PortalSession, SessionStatus


class InvalidStateTransitionError(Exception):
    """Raised when attempting an illegal state transition in portal_sessions."""


ALLOWED_TRANSITIONS: Mapping[SessionStatus, frozenset[SessionStatus]] = {
    SessionStatus.INIT: frozenset(
        {
            SessionStatus.CONSENTED,
            SessionStatus.DECLINED,
            SessionStatus.EXPIRED,
            SessionStatus.ERROR,
        }
    ),
    SessionStatus.CONSENTED: frozenset(
        {
            SessionStatus.GRANT_INITIATED,
            SessionStatus.ERROR,
        }
    ),
    SessionStatus.DECLINED: frozenset(),
    SessionStatus.GRANT_INITIATED: frozenset(),
    SessionStatus.EXPIRED: frozenset(),
    SessionStatus.ERROR: frozenset(),
}


def is_valid_transition(current: SessionStatus, target: SessionStatus) -> bool:
    """Return True if transitioning from current to target is permitted."""
    return target in ALLOWED_TRANSITIONS.get(current, frozenset())


def assert_valid_transition(current: SessionStatus, target: SessionStatus) -> None:
    """Raise InvalidStateTransitionError if transitioning from current to target is illegal."""
    if not is_valid_transition(current, target):
        raise InvalidStateTransitionError(
            f"Illegal session transition: {current.value} -> {target.value}"
        )


def build_atomic_init_transition_stmt(
    session_token: str,
    target_status: SessionStatus,
    now_utc: datetime,
    is_postgres: bool,
) -> Update:
    """Build atomic UPDATE statement guarding INIT status and non-expired TTL.

    On PostgreSQL this compiles directly to:
      UPDATE portal_sessions
      SET status = :target_status, decided_at = now()
      WHERE portal_sessions.session_token = :session_token
        AND portal_sessions.status = 'INIT'
        AND portal_sessions.expires_at > now()
    """
    if target_status not in {SessionStatus.CONSENTED, SessionStatus.DECLINED}:
        raise InvalidStateTransitionError(
            f"Atomic decision target must be CONSENTED or DECLINED, got {target_status.value}"
        )

    db_now = func.now() if is_postgres else now_utc
    return (
        update(PortalSession)
        .where(
            PortalSession.session_token == session_token,
            PortalSession.status == SessionStatus.INIT.value,
            PortalSession.expires_at > db_now,
        )
        .values(
            status=target_status.value,
            decided_at=db_now,
        )
    )


def build_atomic_expire_init_stmt(
    session_id: uuid.UUID,
    now_utc: datetime,
    is_postgres: bool,
) -> Update:
    """Build atomic UPDATE moving an expired INIT session to EXPIRED using DB clock on PG."""
    assert_valid_transition(SessionStatus.INIT, SessionStatus.EXPIRED)
    db_now = func.now() if is_postgres else now_utc
    return (
        update(PortalSession)
        .where(
            PortalSession.id == session_id,
            PortalSession.status == SessionStatus.INIT.value,
            PortalSession.expires_at <= db_now,
        )
        .values(
            status=SessionStatus.EXPIRED.value,
            decided_at=db_now,
        )
    )
