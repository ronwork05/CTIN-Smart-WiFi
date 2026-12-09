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


def test_hpe_instant_on_endpoint_fails_closed_503_until_verified(client) -> None:
    resp = client.get(
        "/portal/hpe_instant_on",
        params={"ap_id": "ap22-lab-01"},
        follow_redirects=False,
    )
    assert resp.status_code == 503
    assert "location" not in resp.headers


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
