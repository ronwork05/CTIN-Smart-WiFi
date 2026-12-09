"""Tests for atomic state machine transitions, multi-tenant routing, expiry, and anti-replay."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.dialects import postgresql

from app.db.models import AuditEvent, AuditEventType, PortalSession, SessionStatus
from app.db.state_machine import (
    build_atomic_init_transition_stmt as build_atomic_transition_stmt,
)
from tests.conftest import extract_session_token


def test_happy_path_init_to_grant_initiated(client) -> None:
    entry_resp = client.get(
        "/portal",
        params={
            "ap_id": "mock-ap-01",
            "grant_url": "https://mock-ap.local/grant",
            "client_mac": "02:00:00:00:00:01",
            "session_ref": "happy-01",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )
    assert entry_resp.status_code == 200
    assert "Dự án Demo A" in entry_resp.text
    token = extract_session_token(entry_resp.text)

    decision_resp = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )
    assert decision_resp.status_code == 302
    location = decision_resp.headers["location"]
    assert location.startswith("https://mock-ap.local/grant?")
    assert f"session_token={token}" in location
    assert "correlation_key=mock-happy-01" in location

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
        assert session is not None
        assert session.status == SessionStatus.GRANT_INITIATED.value
        assert session.decided_at is not None
        assert session.os_family == "Windows"

        events = list(
            db.scalars(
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
        assert events[-1].correlation_key == "mock-happy-01"


def test_multi_tenant_isolation_and_url_tampering_defense(client) -> None:
    # Even if client passes project_id=proj-demo-b, server MUST resolve mock-ap-01 -> proj-demo-a
    resp_a = client.get(
        "/portal",
        params={
            "ap_id": "mock-ap-01",
            "grant_url": "https://mock-ap.local/grant",
            "project_id": "proj-demo-b",
        },
        headers={"Accept": "application/json"},
    )
    assert resp_a.status_code == 200
    data_a = resp_a.json()
    assert data_a["project_code"] == "proj-demo-a"
    assert data_a["site_code"] == "site-a-lab-01"

    resp_b = client.get(
        "/portal",
        params={
            "ap_id": "mock-ap-02",
            "grant_url": "https://mock-ap.local/grant",
            "project_id": "proj-demo-a",
        },
        headers={"Accept": "application/json"},
    )
    assert resp_b.status_code == 200
    data_b = resp_b.json()
    assert data_b["project_code"] == "proj-demo-b"
    assert data_b["site_code"] == "site-b-lab-02"


def test_decline_flow_blocks_internet_and_prevents_replay(client) -> None:
    entry_resp = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
    )
    token = extract_session_token(entry_resp.text)

    decline_resp = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "decline"},
        follow_redirects=False,
    )
    assert decline_resp.status_code == 200
    assert "location" not in decline_resp.headers
    assert "từ chối" in decline_resp.text.lower()

    # Replaying same token with consent MUST fail closed (403)
    replay_resp = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )
    assert replay_resp.status_code == 403
    assert "location" not in replay_resp.headers

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
        assert session is not None
        assert session.status == SessionStatus.DECLINED.value


def test_expired_session_transitions_to_expired_and_fails_closed(client) -> None:
    entry_resp = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
    )
    token = extract_session_token(entry_resp.text)

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        db.execute(
            update(PortalSession)
            .where(PortalSession.session_token == token)
            .values(expires_at=datetime.now(timezone.utc) - timedelta(seconds=10))
        )
        db.commit()

    resp = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )
    assert resp.status_code == 403
    assert "location" not in resp.headers

    with session_factory() as db:
        session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
        assert session is not None
        assert session.status == SessionStatus.EXPIRED.value
        event_types = list(
            db.scalars(
                select(AuditEvent.event_type)
                .where(AuditEvent.session_id == session.id)
                .order_by(AuditEvent.id.asc())
            )
        )
        assert event_types == [AuditEventType.IMPRESSION.value, AuditEventType.EXPIRED.value]


def test_sequential_replay_after_grant_is_blocked(client) -> None:
    entry_resp = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
    )
    token = extract_session_token(entry_resp.text)

    first = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )
    assert first.status_code == 302

    second = client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )
    assert second.status_code == 403
    assert "location" not in second.headers

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
        assert session is not None
        assert session.status == SessionStatus.GRANT_INITIATED.value
        event_types = list(
            db.scalars(
                select(AuditEvent.event_type)
                .where(AuditEvent.session_id == session.id)
                .order_by(AuditEvent.id.asc())
            )
        )
        assert event_types == [
            AuditEventType.IMPRESSION.value,
            AuditEventType.CONSENT.value,
            AuditEventType.GRANT_INITIATED.value,
            AuditEventType.ERROR.value,
        ]


def test_concurrent_race_condition_allows_only_one_grant(app_instance) -> None:
    from fastapi.testclient import TestClient

    with TestClient(app_instance) as setup_client:
        entry_resp = setup_client.get(
            "/portal",
            params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        )
        token = extract_session_token(entry_resp.text)

    def _submit_consent() -> int:
        with TestClient(app_instance) as worker_client:
            r = worker_client.post(
                "/portal/decision",
                data={"session_token": token, "decision": "consent"},
                follow_redirects=False,
            )
            return r.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_submit_consent)
        f2 = pool.submit(_submit_consent)
        statuses = sorted([f1.result(), f2.result()])

    assert statuses == [302, 403]


def test_postgres_atomic_sql_contains_status_init_and_expires_gt_now() -> None:
    stmt = build_atomic_transition_stmt(
        session_token="tok-xyz",
        target_status=SessionStatus.CONSENTED,
        now_utc=datetime.now(timezone.utc),
        is_postgres=True,
    )
    compiled = str(stmt.compile(dialect=postgresql.dialect()))
    assert "UPDATE portal_sessions" in compiled
    assert "portal_sessions.status =" in compiled
    assert "portal_sessions.expires_at > now()" in compiled
