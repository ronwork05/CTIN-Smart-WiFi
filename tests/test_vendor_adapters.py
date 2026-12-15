"""Tests for VendorAdapter contract, Open Redirect protection, Fail-Closed, and extensibility."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any, Mapping

import pytest
from sqlalchemy import select

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
    VendorAdapter,
)
from app.adapters.errors import (
    AdapterIntegrationError,
    AdapterValidationError,
    InvalidGrantTargetError,
)
from app.adapters.hpe_instant_on import HpeInstantOnAdapter
from app.adapters.mock_adapter import MockAdapter
from app.adapters.registry import AdapterRegistry, build_default_registry
from app.adapters.validation import validate_https_grant_target
from app.db.models import DeploymentSite, PortalSession, Project, SessionStatus
from app.services.portal_service import PortalService


def test_poc_adapters_implement_protocol_and_fail_closed_behavior() -> None:
    mock = MockAdapter()
    hpe = HpeInstantOnAdapter()
    assert isinstance(mock, VendorAdapter)
    assert isinstance(hpe, VendorAdapter)

    with pytest.raises(AdapterValidationError):
        mock.parse_entry_request({"grant_url": "https://mock-ap.local/grant"}, {})

    with pytest.raises(AdapterValidationError):
        hpe.parse_entry_request({"network": "Guest-Lab"}, {})

    hpe_entry = hpe.parse_entry_request(
        {
            "cmd": "login",
            "network": "Guest-Lab",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "captive-2022.aio.cloudauth.net",
        },
        {},
    )
    hpe_target = hpe.validate_grant_target(hpe_entry, ["captive-2022.aio.cloudauth.net"])
    hpe_grant = hpe.build_grant_action(
        "tok-1234567890abcdef",
        hpe_entry,
        hpe_target,
        {"allowed_grant_hosts": ["captive-2022.aio.cloudauth.net"]},
    )
    assert hpe_grant.action_type == "HTML_FORM_POST"
    assert hpe_grant.form_action_url == "https://captive-2022.aio.cloudauth.net/cgi-bin/login"
    assert hpe_grant.form_fields["cmd"] == "authenticate"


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
def test_open_redirect_protection_rejects_malicious_targets(
    db_session, adapter_registry, malicious_url: str
) -> None:
    service = PortalService(db_session, adapter_registry, mac_hash_secret="test-secret")
    with pytest.raises(InvalidGrantTargetError):
        service.handle_entry(
            vendor_code="mock",
            query_params={"ap_id": "mock-ap-01", "grant_url": malicious_url},
            headers={},
        )


def test_extensible_future_vendor_adapters_work_without_core_changes(db_session) -> None:
    """Simulate future MVP vendors (UniFi HTML_FORM_POST & MikroTik RADIUS_AUTH) with zero core edits."""

    class UniFiSimAdapter:
        vendor_code = "unifi_sim"

        def capabilities(self) -> AdapterCapabilities:
            return AdapterCapabilities(
                vendor="unifi_sim",
                auth_mechanisms=("HTML_FORM_POST",),
                supports_session_expiry_sync=True,
                supports_radius_accounting=False,
                requires_browser_grant_hop=True,
            )

        def parse_entry_request(
            self, query_params: Mapping[str, str], headers: Mapping[str, str]
        ) -> EntryContext:
            return EntryContext(
                vendor="unifi_sim",
                ap_identifier=query_params["ap"],
                client_mac=query_params.get("id"),
                client_ip=None,
                ssid=query_params.get("ssid"),
                raw_grant_target=query_params["url"],
                user_continue_url=None,
                vendor_session_ref=None,
                os_hint="Android",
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
            return GrantAction(
                action_type="HTML_FORM_POST",
                form_action_url=validated_target.target_url,
                form_fields={"token": session_token},
                correlation_key="unifi-001",
            )

        def build_decline_action(
            self, session_token: str, entry: EntryContext
        ) -> DeclineAction:
            return DeclineAction(message_code="GUEST_DECLINED")

        def extract_reconciliation_keys(
            self, entry: EntryContext, grant_action: GrantAction | None
        ) -> dict[str, str]:
            return {
                "ap_identifier": entry.ap_identifier,
                "correlation_key": grant_action.correlation_key if grant_action else "",
            }

    class MikroTikSimAdapter:
        vendor_code = "mikrotik_sim"

        def capabilities(self) -> AdapterCapabilities:
            return AdapterCapabilities(
                vendor="mikrotik_sim",
                auth_mechanisms=("RADIUS_AUTH",),
                supports_session_expiry_sync=True,
                supports_radius_accounting=True,
                requires_browser_grant_hop=False,
            )

        def parse_entry_request(
            self, query_params: Mapping[str, str], headers: Mapping[str, str]
        ) -> EntryContext:
            return EntryContext(
                vendor="mikrotik_sim",
                ap_identifier=query_params["identity"],
                client_mac=query_params.get("mac"),
                client_ip=query_params.get("ip"),
                ssid=None,
                raw_grant_target=query_params["link_login"],
                user_continue_url=None,
                vendor_session_ref=None,
                os_hint="Windows",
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
            return GrantAction(
                action_type="RADIUS_AUTH",
                radius_username=f"guest-{session_token[:8]}",
                correlation_key="mt-rad-001",
            )

        def build_decline_action(
            self, session_token: str, entry: EntryContext
        ) -> DeclineAction:
            return DeclineAction(message_code="GUEST_DECLINED")

        def extract_reconciliation_keys(
            self, entry: EntryContext, grant_action: GrantAction | None
        ) -> dict[str, str]:
            return {
                "ap_identifier": entry.ap_identifier,
                "correlation_key": grant_action.correlation_key if grant_action else "",
            }

    proj = db_session.scalar(select(Project).where(Project.code == "proj-demo-a"))
    assert proj is not None
    db_session.add_all(
        [
            DeploymentSite(
                project_id=proj.id,
                site_code="site-unifi-sim",
                site_name="UniFi Sim Site",
                vendor="unifi_sim",
                ap_identifier="uap-01",
                allowed_grant_hosts=["unifi.local"],
                login_ttl_seconds=300,
                is_active=True,
            ),
            DeploymentSite(
                project_id=proj.id,
                site_code="site-mt-sim",
                site_name="MikroTik Sim Site",
                vendor="mikrotik_sim",
                ap_identifier="mt-gw-01",
                allowed_grant_hosts=["hotspot.local"],
                login_ttl_seconds=300,
                is_active=True,
            ),
        ]
    )
    db_session.commit()

    registry = build_default_registry()
    registry.register(UniFiSimAdapter())
    registry.register(MikroTikSimAdapter())
    service = PortalService(db_session, registry, mac_hash_secret="test-secret")

    u_entry = service.handle_entry(
        "unifi_sim",
        {"ap": "uap-01", "url": "https://unifi.local/guest/s/default/login"},
        {},
    )
    u_dec = service.handle_decision(u_entry.session_token, "consent")
    assert u_dec.grant_action is not None
    assert u_dec.grant_action.action_type == "HTML_FORM_POST"
    assert u_dec.grant_action.form_action_url == "https://unifi.local/guest/s/default/login"

    m_entry = service.handle_entry(
        "mikrotik_sim",
        {"identity": "mt-gw-01", "link_login": "https://hotspot.local/login"},
        {},
    )
    m_dec = service.handle_decision(m_entry.session_token, "consent")
    assert m_dec.grant_action is not None
    assert m_dec.grant_action.action_type == "RADIUS_AUTH"
    assert m_dec.grant_action.correlation_key == "mt-rad-001"

    m_session = db_session.scalar(
        select(PortalSession).where(PortalSession.session_token == m_entry.session_token)
    )
    assert m_session is not None
    assert m_session.status == SessionStatus.GRANT_INITIATED.value


def test_zero_vendor_branching_in_state_machine_repository_and_service() -> None:
    root = Path(__file__).resolve().parent.parent
    checked_files = [
        root / "app" / "db" / "state_machine.py",
        root / "app" / "db" / "repositories.py",
        root / "app" / "services" / "portal_service.py",
    ]
    for path in checked_files:
        source = path.read_text(encoding="utf-8")
        assert "hpe_instant_on" not in source, f"Vendor literal leaked into {path}"
        assert '"mock"' not in source and "'mock'" not in source, f"Vendor literal leaked into {path}"

        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare):
                left_src = ast.unparse(node.left)
                assert "vendor" not in left_src or "DeploymentSite.vendor" in left_src, (
                    f"Unexpected vendor comparison `{ast.unparse(node)}` in {path}"
                )
