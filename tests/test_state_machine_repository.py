"""Tests for atomic state machine transitions, concurrency, expiry, anti-replay, and multi-tenancy."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import uuid

import pytest
from sqlalchemy import select, update
from sqlalchemy.dialects import postgresql

from app.adapters.errors import InvalidGrantTargetError
from app.db.models import AuditEvent, AuditEventType, PortalSession, SessionStatus
from app.db.repositories import PortalRepository, TransitionOutcome
from app.db.state_machine import (
    InvalidStateTransitionError,
    assert_valid_transition,
    build_atomic_expire_init_stmt,
    build_atomic_init_transition_stmt,
)
from app.services.portal_service import PortalService


def test_state_machine_transition_matrix() -> None:
    assert_valid_transition(SessionStatus.INIT, SessionStatus.CONSENTED)
    assert_valid_transition(SessionStatus.INIT, SessionStatus.DECLINED)
    assert_valid_transition(SessionStatus.INIT, SessionStatus.EXPIRED)
    assert_valid_transition(SessionStatus.INIT, SessionStatus.ERROR)
    assert_valid_transition(SessionStatus.CONSENTED, SessionStatus.GRANT_INITIATED)
    assert_valid_transition(SessionStatus.CONSENTED, SessionStatus.ERROR)

    for terminal in (
        SessionStatus.DECLINED,
        SessionStatus.GRANT_INITIATED,
        SessionStatus.EXPIRED,
        SessionStatus.ERROR,
    ):
        for target in SessionStatus:
            with pytest.raises(InvalidStateTransitionError):
                assert_valid_transition(terminal, target)


def test_postgres_atomic_sql_contains_status_init_and_expires_gt_now() -> None:
    stmt = build_atomic_init_transition_stmt(
        session_token="tok-pg-check",
        target_status=SessionStatus.CONSENTED,
        now_utc=datetime.now(timezone.utc),
        is_postgres=True,
    )
    compiled = str(stmt.compile(dialect=postgresql.dialect()))
    assert "UPDATE portal_sessions" in compiled
    assert "portal_sessions.status =" in compiled
    assert "portal_sessions.expires_at > now()" in compiled


def test_postgres_expiry_sql_uses_db_now_clock() -> None:
    stmt = build_atomic_expire_init_stmt(
        session_id=uuid.uuid4(),
        now_utc=datetime.now(timezone.utc),
        is_postgres=True,
    )
    compiled = str(stmt.compile(dialect=postgresql.dialect()))
    assert "UPDATE portal_sessions" in compiled
    assert "portal_sessions.status =" in compiled
    assert "portal_sessions.expires_at <= now()" in compiled


def test_happy_path_init_to_grant_initiated_and_multi_tenant(
    db_session, adapter_registry
) -> None:
    service = PortalService(db_session, adapter_registry, mac_hash_secret="test-secret")

    # Tampered project_id query param MUST be ignored in favor of server-side site lookup
    entry_a = service.handle_entry(
        vendor_code="mock",
        query_params={
            "ap_id": "mock-ap-01",
            "grant_url": "https://mock-ap.local/grant",
            "client_mac": "02:00:00:00:00:01",
            "session_ref": "demo-a-01",
            "project_id": "proj-demo-b",
        },
        headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"},
    )
    assert entry_a.project_code == "proj-demo-a"
    assert entry_a.site_code == "site-a-lab-01"

    entry_b = service.handle_entry(
        vendor_code="mock",
        query_params={
            "ap_id": "mock-ap-02",
            "grant_url": "https://mock-ap.local/grant",
            "project_id": "proj-demo-a",
        },
        headers={"User-Agent": "Mozilla/5.0 (Linux; Android 14)"},
    )
    assert entry_b.project_code == "proj-demo-b"
    assert entry_b.site_code == "site-b-lab-02"

    decision = service.handle_decision(entry_a.session_token, "consent")
    assert decision.outcome == "grant_initiated"
    assert decision.grant_action is not None
    assert decision.grant_action.correlation_key == "mock-demo-a-01"
    assert decision.grant_action.redirect_url is not None
    assert decision.grant_action.redirect_url.startswith("https://mock-ap.local/grant?")

    session = db_session.scalar(
        select(PortalSession).where(PortalSession.session_token == entry_a.session_token)
    )
    assert session is not None
    assert session.status == SessionStatus.GRANT_INITIATED.value
    assert session.client_mac_hash is not None
    assert session.client_mac_hash.startswith("sha256:")

    events = list(
        db_session.scalars(
            select(AuditEvent)
            .where(AuditEvent.session_id == session.id)
            .order_by(AuditEvent.id.asc())
        )
    )
    assert [e.event_type for e in events] == [
        AuditEventType.IMPRESSION.value,
        AuditEventType.CONSENT.value,
        AuditEventType.GRANT_INITIATED.value,
    ]


def test_decline_expiry_and_replay_fail_closed(db_session, adapter_registry) -> None:
    service = PortalService(db_session, adapter_registry, mac_hash_secret="test-secret")

    # 1. Decline flow + replay attempt
    declined_entry = service.handle_entry(
        vendor_code="mock",
        query_params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        headers={},
    )
    dec_res = service.handle_decision(declined_entry.session_token, "decline")
    assert dec_res.outcome == "declined"
    assert dec_res.grant_action is None

    with pytest.raises(InvalidGrantTargetError) as replay_exc:
        service.handle_decision(declined_entry.session_token, "consent")
    assert replay_exc.value.error_code == "session_replay"

    # 2. Expired TTL flow
    expired_entry = service.handle_entry(
        vendor_code="mock",
        query_params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        headers={},
    )
    db_session.execute(
        update(PortalSession)
        .where(PortalSession.session_token == expired_entry.session_token)
        .values(expires_at=datetime.now(timezone.utc) - timedelta(seconds=5))
    )
    db_session.commit()

    with pytest.raises(InvalidGrantTargetError) as exp_exc:
        service.handle_decision(expired_entry.session_token, "consent")
    assert exp_exc.value.error_code == "session_expired"

    exp_session = db_session.scalar(
        select(PortalSession).where(PortalSession.session_token == expired_entry.session_token)
    )
    assert exp_session is not None
    assert exp_session.status == SessionStatus.EXPIRED.value


def test_concurrent_race_condition_allows_single_atomic_winner(
    session_factory, adapter_registry
) -> None:
    with session_factory() as db:
        service = PortalService(db, adapter_registry, mac_hash_secret="test-secret")
        entry = service.handle_entry(
            vendor_code="mock",
            query_params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
            headers={},
        )
        token = entry.session_token

    def _worker() -> TransitionOutcome:
        with session_factory() as worker_db:
            repo = PortalRepository(worker_db)
            res = repo.transition_init_atomic(
                session_token=token,
                target_status=SessionStatus.CONSENTED,
            )
            return res.outcome

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_worker)
        f2 = pool.submit(_worker)
        outcomes = sorted([f1.result().value, f2.result().value])

    assert outcomes == [TransitionOutcome.REPLAY.value, TransitionOutcome.SUCCEEDED.value]
