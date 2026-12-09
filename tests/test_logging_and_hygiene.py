"""Tests for UTC JSON logging format, MAC hashing, and PII/secret redaction."""

from __future__ import annotations

import json
import logging

from sqlalchemy import select

from app.db.models import AuditEvent, PortalSession
from app.logging_config import UtcJsonFormatter, hash_client_mac
from tests.conftest import extract_session_token


def test_utc_json_formatter_emits_required_fields_and_redacts_secrets() -> None:
    formatter = UtcJsonFormatter()
    record = logging.LogRecord(
        name="ctin.portal.service",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Portal grant initiated",
        args=(),
        exc_info=None,
    )
    record.event = "portal_grant_initiated"
    record.session_id = "11111111-1111-1111-1111-111111111111"
    record.correlation_key = "mock-abc123"
    record.request_id = "req-999"
    record.session_token = "super-secret-token"
    record.client_mac = "AA:BB:CC:DD:EE:FF"
    record.radius_shared_secret = "radius-pass"

    parsed = json.loads(formatter.format(record))
    assert parsed["timestamp_utc"].endswith("Z")
    assert parsed["session_id"] == "11111111-1111-1111-1111-111111111111"
    assert parsed["correlation_key"] == "mock-abc123"
    assert parsed["request_id"] == "req-999"
    assert parsed["session_token"] == "[REDACTED]"
    assert parsed["client_mac"] == "[REDACTED]"
    assert parsed["radius_shared_secret"] == "[REDACTED]"
    assert "super-secret-token" not in json.dumps(parsed)
    assert "AA:BB:CC:DD:EE:FF" not in json.dumps(parsed)


def test_hash_client_mac_is_deterministic_and_non_reversible() -> None:
    raw = "AA:BB:CC:11:22:33"
    hashed_upper = hash_client_mac(raw, "secret-1")
    hashed_lower = hash_client_mac("aa:bb:cc:11:22:33", "secret-1")
    assert hashed_upper is not None
    assert hashed_upper == hashed_lower
    assert hashed_upper.startswith("sha256:")
    assert "aa:bb:cc" not in hashed_upper.lower()
    assert hash_client_mac(None, "secret-1") is None
    assert hash_client_mac("   ", "secret-1") is None


def test_raw_client_mac_is_never_persisted_in_db(client) -> None:
    raw_mac = "02:aa:bb:cc:dd:ee"
    entry_resp = client.get(
        "/portal",
        params={
            "ap_id": "mock-ap-01",
            "grant_url": "https://mock-ap.local/grant",
            "client_mac": raw_mac,
        },
    )
    token = extract_session_token(entry_resp.text)

    client.post(
        "/portal/decision",
        data={"session_token": token, "decision": "consent"},
        follow_redirects=False,
    )

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
        assert session is not None
        assert session.client_mac_hash is not None
        assert session.client_mac_hash.startswith("sha256:")
        assert raw_mac not in json.dumps(session.entry_metadata_json)

        events = list(db.scalars(select(AuditEvent).where(AuditEvent.session_id == session.id)))
        for ev in events:
            assert ev.client_mac_hash == session.client_mac_hash
            assert raw_mac not in json.dumps(ev.metadata_json)
