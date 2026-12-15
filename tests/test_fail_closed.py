"""Tests for Fail-Closed behavior across validation, tenant lookup, adapter failure, and DB outage."""

from __future__ import annotations

from typing import Any, Mapping

from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
)
from app.adapters.errors import AdapterIntegrationError
from app.adapters.registry import AdapterRegistry
from app.adapters.validation import validate_https_grant_target
from app.db.models import AuditEvent, AuditEventType, DeploymentSite, PortalSession, Project, SessionStatus
from tests.conftest import extract_session_token


def test_missing_entry_params_fail_closed_400(client) -> None:
    resp_missing_ap = client.get(
        "/portal",
        params={"grant_url": "https://mock-ap.local/grant"},
        follow_redirects=False,
    )
    assert resp_missing_ap.status_code == 400
    assert "location" not in resp_missing_ap.headers

    resp_missing_grant = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01"},
        follow_redirects=False,
    )
    assert resp_missing_grant.status_code == 400
    assert "location" not in resp_missing_grant.headers


def test_unknown_or_inactive_site_fails_closed_403(client) -> None:
    resp = client.get(
        "/portal",
        params={"ap_id": "unknown-ap-99", "grant_url": "https://mock-ap.local/grant"},
        follow_redirects=False,
    )
    assert resp.status_code == 403
    assert "location" not in resp.headers


def test_hpe_instant_on_endpoint_fails_closed_and_supports_branch_a_flow(client) -> None:
    # Missing required query params -> Fail-Closed 400
    resp_missing = client.get("/portal/hpe_instant_on", follow_redirects=False)
    assert resp_missing.status_code == 400
    assert "location" not in resp_missing.headers

    # Unknown site -> Fail-Closed 403
    resp_unknown = client.get(
        "/portal/hpe_instant_on",
        params={
            "cmd": "login",
            "network": "Unknown-SSID",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "captive-2022.aio.cloudauth.net",
        },
        follow_redirects=False,
    )
    assert resp_unknown.status_code == 403
    assert "location" not in resp_unknown.headers

    # Seed AP22 Branch A sites for proj-demo-a and proj-demo-b
    with client.app.state.session_factory() as db:
        proj_a = db.scalar(select(Project).where(Project.code == "proj-demo-a"))
        proj_b = db.scalar(select(Project).where(Project.code == "proj-demo-b"))
        assert proj_a is not None and proj_b is not None
        db.add_all(
            [
                DeploymentSite(
                    project_id=proj_a.id,
                    site_code="site-a-ap22-test",
                    site_name="AP22 Lab A",
                    vendor="hpe_instant_on",
                    ap_identifier="CTIN-SmartWiFi-Lab::CTIN-Lab-DemoA",
                    ssid_name="CTIN-Lab-DemoA",
                    allowed_grant_hosts=["captive-2022.aio.cloudauth.net"],
                    login_ttl_seconds=300,
                    is_active=True,
                ),
                DeploymentSite(
                    project_id=proj_b.id,
                    site_code="site-b-ap22-test",
                    site_name="AP22 Lab B",
                    vendor="hpe_instant_on",
                    ap_identifier="CTIN-SmartWiFi-Lab::CTIN-Lab-DemoB",
                    ssid_name="CTIN-Lab-DemoB",
                    allowed_grant_hosts=["captive-2022.aio.cloudauth.net"],
                    login_ttl_seconds=300,
                    is_active=True,
                ),
            ]
        )
        db.commit()

    # Unlisted post host -> Fail-Closed 403
    resp_evil = client.get(
        "/portal/hpe_instant_on",
        params={
            "cmd": "login",
            "network": "CTIN-Lab-DemoA",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "evil.example",
        },
        follow_redirects=False,
    )
    assert resp_evil.status_code == 403
    assert "location" not in resp_evil.headers

    # Multi-tenant entry A & B
    entry_a = client.get(
        "/portal/hpe_instant_on",
        params={
            "cmd": "login",
            "network": "CTIN-Lab-DemoA",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "captive-2022.aio.cloudauth.net",
            "mac": "02:00:00:00:00:01",
            "apmac": "02:aa:bb:11:22:33",
            "url": "http://neverssl.com/",
        },
    )
    assert entry_a.status_code == 200
    assert "Dự án Demo A" in entry_a.text
    token_a = extract_session_token(entry_a.text)

    entry_b = client.get(
        "/portal/hpe_instant_on",
        params={
            "cmd": "login",
            "network": "CTIN-Lab-DemoB",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "captive-2022.aio.cloudauth.net",
        },
    )
    assert entry_b.status_code == 200
    assert "Dự án Demo B" in entry_b.text
    token_b = extract_session_token(entry_b.text)

    # Consent -> auto-submitting HTML_FORM_POST to captive-2022.aio.cloudauth.net/cgi-bin/login
    consent_resp = client.post(
        "/portal/decision",
        data={"session_token": token_a, "decision": "consent"},
        follow_redirects=False,
    )
    assert consent_resp.status_code == 200
    assert 'action="https://captive-2022.aio.cloudauth.net/cgi-bin/login"' in consent_resp.text
    assert 'name="cmd" value="authenticate"' in consent_resp.text
    assert f'name="password" value="{token_a}"' in consent_resp.text

    # Decline -> 200 Fail-Closed, replay -> 403
    decline_resp = client.post(
        "/portal/decision",
        data={"session_token": token_b, "decision": "decline"},
        follow_redirects=False,
    )
    assert decline_resp.status_code == 200
    assert "location" not in decline_resp.headers

    replay_resp = client.post(
        "/portal/decision",
        data={"session_token": token_b, "decision": "consent"},
        follow_redirects=False,
    )
    assert replay_resp.status_code == 403
    assert "location" not in replay_resp.headers


def test_adapter_integration_error_during_grant_marks_session_error_503(app_factory) -> None:
    class FailingGrantAdapter:
        vendor_code = "failing_aaa"

        def capabilities(self) -> AdapterCapabilities:
            return AdapterCapabilities(
                vendor="failing_aaa",
                auth_mechanisms=("RADIUS_AUTH",),
                supports_session_expiry_sync=False,
                supports_radius_accounting=False,
                requires_browser_grant_hop=False,
            )

        def parse_entry_request(
            self, query_params: Mapping[str, str], headers: Mapping[str, str]
        ) -> EntryContext:
            return EntryContext(
                vendor="failing_aaa",
                ap_identifier=query_params["ap_id"],
                client_mac=None,
                client_ip=None,
                ssid=None,
                raw_grant_target=query_params["grant_url"],
                user_continue_url=None,
                vendor_session_ref=None,
                os_hint="Unknown",
            )

        def validate_grant_target(
            self, entry: EntryContext, allowed_grant_hosts: list[str]
        ) -> ValidatedGrantTarget:
            return validate_https_grant_target(entry.raw_grant_target, allowed_grant_hosts)

        def build_grant_action(
            self,
            session_token: str,
            entry: EntryContext,
            validated_target: ValidatedGrantTarget,
            site_config: Mapping[str, Any],
        ) -> GrantAction:
            raise AdapterIntegrationError("aaa_unreachable", "RADIUS backend unreachable")

        def build_decline_action(
            self, session_token: str, entry: EntryContext
        ) -> DeclineAction:
            return DeclineAction(message_code="GUEST_DECLINED")

        def extract_reconciliation_keys(
            self, entry: EntryContext, grant_action: GrantAction | None
        ) -> dict[str, str]:
            return {"ap_identifier": entry.ap_identifier}

    registry = AdapterRegistry()
    registry.register(FailingGrantAdapter())
    app = app_factory(registry=registry)

    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        with app.state.session_factory() as db:
            proj = db.scalar(select(Project).where(Project.code == "proj-demo-a"))
            assert proj is not None
            db.add(
                DeploymentSite(
                    project_id=proj.id,
                    site_code="site-aaa-fail",
                    site_name="AAA Fail Site",
                    vendor="failing_aaa",
                    ap_identifier="aaa-ap-01",
                    allowed_grant_hosts=["mock-ap.local"],
                    login_ttl_seconds=300,
                    is_active=True,
                )
            )
            db.commit()

        entry_resp = client.get(
            "/portal/failing_aaa",
            params={"ap_id": "aaa-ap-01", "grant_url": "https://mock-ap.local/grant"},
        )
        assert entry_resp.status_code == 200
        token = extract_session_token(entry_resp.text)

        decision_resp = client.post(
            "/portal/decision",
            data={"session_token": token, "decision": "consent"},
            follow_redirects=False,
        )
        assert decision_resp.status_code == 503
        assert "location" not in decision_resp.headers

        with app.state.session_factory() as db:
            session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
            assert session is not None
            assert session.status == SessionStatus.ERROR.value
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
                AuditEventType.ERROR.value,
            ]


def test_database_outage_returns_fail_closed_503(app_instance) -> None:
    from fastapi.testclient import TestClient

    class BrokenSession:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def execute(self, *args, **kwargs):
            raise OperationalError("SELECT 1", {}, Exception("db connection lost"))

        def scalar(self, *args, **kwargs):
            raise OperationalError("SELECT 1", {}, Exception("db connection lost"))

        def add(self, *args, **kwargs):
            return None

        def commit(self):
            raise OperationalError("COMMIT", {}, Exception("db connection lost"))

        def rollback(self):
            return None

    original_factory = app_instance.state.session_factory
    app_instance.state.session_factory = lambda: BrokenSession()
    try:
        with TestClient(app_instance, raise_server_exceptions=False) as client:
            hz = client.get("/healthz")
            assert hz.status_code == 503
            assert hz.json()["status"] == "degraded"

            portal = client.get(
                "/portal",
                params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
                follow_redirects=False,
            )
            assert portal.status_code == 503
            assert "location" not in portal.headers
            assert "OperationalError" not in portal.text

            decision = client.post(
                "/portal/decision",
                data={"session_token": "any-token", "decision": "consent"},
                follow_redirects=False,
            )
            assert decision.status_code == 503
            assert "location" not in decision.headers
    finally:
        app_instance.state.session_factory = original_factory


def test_decision_and_unknown_vendor_errors_record_audit_events_without_leaking_token(
    client,
) -> None:
    resp_vendor = client.get(
        "/portal/nonexistent_vendor",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        follow_redirects=False,
    )
    assert resp_vendor.status_code == 503
    assert "location" not in resp_vendor.headers

    resp_missing_tok = client.post(
        "/portal/decision",
        data={"session_token": "", "decision": "consent"},
        follow_redirects=False,
    )
    assert resp_missing_tok.status_code == 400
    assert "location" not in resp_missing_tok.headers

    resp_bad_decision = client.post(
        "/portal/decision",
        data={"session_token": "some-tok", "decision": "invalid"},
        follow_redirects=False,
    )
    assert resp_bad_decision.status_code == 400
    assert "location" not in resp_bad_decision.headers

    unknown_token = "secret-unknown-tok-123"
    resp_unknown_tok = client.post(
        "/portal/decision",
        data={"session_token": unknown_token, "decision": "consent"},
        follow_redirects=False,
    )
    assert resp_unknown_tok.status_code == 403
    assert "location" not in resp_unknown_tok.headers

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        errors = list(
            db.scalars(
                select(AuditEvent)
                .where(AuditEvent.event_type == AuditEventType.ERROR.value)
                .order_by(AuditEvent.id.asc())
            )
        )
        codes = {ev.metadata_json.get("error_code") for ev in errors}
        assert {
            "unknown_vendor",
            "missing_session_token",
            "invalid_decision",
            "invalid_session",
        }.issubset(codes)
        for ev in errors:
            assert unknown_token not in str(ev.metadata_json)


def test_portal_responses_set_no_store_cache_headers(client) -> None:
    entry_resp = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        follow_redirects=False,
    )
    assert entry_resp.status_code == 200
    assert entry_resp.headers.get("cache-control") == "no-store"
    assert entry_resp.headers.get("pragma") == "no-cache"
    token_consent = extract_session_token(entry_resp.text)

    consent_resp = client.post(
        "/portal/decision",
        data={"session_token": token_consent, "decision": "consent"},
        follow_redirects=False,
    )
    assert consent_resp.status_code == 302
    assert consent_resp.headers.get("cache-control") == "no-store"

    entry_decline = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": "https://mock-ap.local/grant"},
        follow_redirects=False,
    )
    token_decline = extract_session_token(entry_decline.text)
    decline_resp = client.post(
        "/portal/decision",
        data={"session_token": token_decline, "decision": "decline"},
        follow_redirects=False,
    )
    assert decline_resp.status_code == 200
    assert decline_resp.headers.get("cache-control") == "no-store"

    err_400 = client.post(
        "/portal/decision",
        data={"session_token": "", "decision": "consent"},
        follow_redirects=False,
    )
    assert err_400.status_code == 400
    assert err_400.headers.get("cache-control") == "no-store"

    err_403 = client.post(
        "/portal/decision",
        data={"session_token": "unknown-tok", "decision": "consent"},
        follow_redirects=False,
    )
    assert err_403.status_code == 403
    assert err_403.headers.get("cache-control") == "no-store"
