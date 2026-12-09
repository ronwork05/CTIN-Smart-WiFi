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


def test_portal_service_logs_include_client_mac_hash_and_ap_mac_without_raw_mac(client) -> None:
    raw_mac = "02:aa:bb:cc:dd:ee"
    records: list[str] = []

    class _CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(self.format(record))

    handler = _CaptureHandler()
    handler.setFormatter(UtcJsonFormatter())
    service_logger = logging.getLogger("ctin.portal.service")
    service_logger.addHandler(handler)
    service_logger.setLevel(logging.INFO)
    try:
        entry_resp = client.get(
            "/portal",
            params={
                "ap_id": "mock-ap-01",
                "grant_url": "https://mock-ap.local/grant",
                "client_mac": raw_mac,
                "session_ref": "log-mac-01",
            },
        )
        assert entry_resp.status_code == 200
        token = extract_session_token(entry_resp.text)

        decision_resp = client.post(
            "/portal/decision",
            data={"session_token": token, "decision": "consent"},
            follow_redirects=False,
        )
        assert decision_resp.status_code == 302
    finally:
        service_logger.removeHandler(handler)

    parsed_logs = [json.loads(line) for line in records]
    assert len(parsed_logs) >= 2
    events_by_name = {item["event"]: item for item in parsed_logs}
    assert "portal_impression" in events_by_name
    assert "portal_grant_initiated" in events_by_name

    for ev_name in ("portal_impression", "portal_grant_initiated"):
        item = events_by_name[ev_name]
        assert item["timestamp_utc"].endswith("Z")
        assert item["session_id"]
        assert item["ap_mac"] == "mock-ap-01"
        assert item["client_mac_hash"].startswith("sha256:")
        assert raw_mac not in json.dumps(item)
