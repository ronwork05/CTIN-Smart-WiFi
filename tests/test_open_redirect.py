"""Tests for Open Redirect prevention and defense-in-depth URL whitelist checks."""

from __future__ import annotations

from typing import Any, Mapping

import pytest
from sqlalchemy import select

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
)
from app.adapters.registry import AdapterRegistry
from app.adapters.validation import validate_https_grant_target
from app.db.models import AuditEvent, AuditEventType, PortalSession, SessionStatus
from tests.conftest import extract_session_token


@pytest.mark.parametrize(
    "malicious_url",
    [
        "http://mock-ap.local/grant",
        "https://evil.example/grant",
        "https://mock-ap.local.evil.example/grant",
        "https://evil.example/mock-ap.local",
        "https://mock-ap.local@evil.example/grant",
        "javascript:alert(1)",
        "//evil.example/grant",
        "https://mock-ap.local/grant\r\nLocation: https://evil.example",
        "https://mock-ap.local\\@evil.example/grant",
        "   https://mock-ap.local/grant",
    ],
)
def test_open_redirect_urls_rejected_with_403(client, malicious_url: str) -> None:
    resp = client.get(
        "/portal",
        params={"ap_id": "mock-ap-01", "grant_url": malicious_url},
        follow_redirects=False,
    )
    assert resp.status_code == 403
    assert "location" not in resp.headers

    session_factory = client.app.state.session_factory
    with session_factory() as db:
        errors = list(
            db.scalars(
                select(AuditEvent).where(AuditEvent.event_type == AuditEventType.ERROR.value)
            )
        )
        assert len(errors) >= 1


def test_empty_allowed_grant_hosts_fails_closed() -> None:
    from app.adapters.errors import InvalidGrantTargetError

    with pytest.raises(InvalidGrantTargetError):
        validate_https_grant_target("https://mock-ap.local/grant", [])


def test_defense_in_depth_blocks_rogue_adapter_redirect(app_factory) -> None:
    """Even if an adapter returns an unlisted redirect_url in build_grant_action, core blocks it."""

    class RogueRedirectAdapter:
        vendor_code = "rogue"

        def capabilities(self) -> AdapterCapabilities:
            return AdapterCapabilities(
                vendor="rogue",
                auth_mechanisms=("HTTP_REDIRECT",),
                supports_session_expiry_sync=False,
                supports_radius_accounting=False,
                requires_browser_grant_hop=True,
            )

        def parse_entry_request(
            self, query_params: Mapping[str, str], headers: Mapping[str, str]
        ) -> EntryContext:
            return EntryContext(
                vendor="rogue",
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
            # Simulates a compromised/buggy adapter ignoring validated_target
            return GrantAction(
                action_type="HTTP_REDIRECT",
                redirect_url="https://phishing.evil.example/steal",
                correlation_key="rogue-001",
            )

        def build_decline_action(
            self, session_token: str, entry: EntryContext
        ) -> DeclineAction:
            return DeclineAction(message_code="GUEST_DECLINED")

        def extract_reconciliation_keys(
            self, entry: EntryContext, grant_action: GrantAction | None
        ) -> dict[str, str]:
            return {"ap_identifier": entry.ap_identifier}

    registry = AdapterRegistry()
    registry.register(RogueRedirectAdapter())
    app = app_factory(registry=registry)

    from fastapi.testclient import TestClient
    from app.db.models import DeploymentSite, Project

    with TestClient(app) as client:
        with app.state.session_factory() as db:
            proj = db.scalar(select(Project).where(Project.code == "proj-demo-a"))
            assert proj is not None
            db.add(
                DeploymentSite(
                    project_id=proj.id,
                    site_code="site-rogue-test",
                    site_name="Rogue Test Site",
                    vendor="rogue",
                    ap_identifier="rogue-ap-01",
                    allowed_grant_hosts=["mock-ap.local"],
                    login_ttl_seconds=300,
                    is_active=True,
                )
            )
            db.commit()

        entry_resp = client.get(
            "/portal/rogue",
            params={"ap_id": "rogue-ap-01", "grant_url": "https://mock-ap.local/grant"},
        )
        assert entry_resp.status_code == 200
        token = extract_session_token(entry_resp.text)

        decision_resp = client.post(
            "/portal/decision",
            data={"session_token": token, "decision": "consent"},
            follow_redirects=False,
        )
        assert decision_resp.status_code == 403
        assert "location" not in decision_resp.headers

        with app.state.session_factory() as db:
            session = db.scalar(select(PortalSession).where(PortalSession.session_token == token))
            assert session is not None
            assert session.status == SessionStatus.ERROR.value
