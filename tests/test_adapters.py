"""Tests for VendorAdapter contract, MockAdapter, HpeInstantOnAdapter, and zero router branching."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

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
from app.adapters.registry import build_default_registry


def test_adapters_implement_vendor_adapter_protocol() -> None:
    mock = MockAdapter()
    hpe = HpeInstantOnAdapter()

    assert isinstance(mock, VendorAdapter)
    assert isinstance(hpe, VendorAdapter)
    assert mock.vendor_code == "mock"
    assert hpe.vendor_code == "hpe_instant_on"

    for method_name in (
        "capabilities",
        "parse_entry_request",
        "validate_grant_target",
        "build_grant_action",
        "build_decline_action",
        "extract_reconciliation_keys",
    ):
        assert callable(getattr(mock, method_name))
        assert callable(getattr(hpe, method_name))


def test_registry_and_capabilities() -> None:
    registry = build_default_registry()
    caps = {c.vendor: c for c in registry.list_capabilities()}
    assert isinstance(caps["mock"], AdapterCapabilities)
    assert isinstance(caps["hpe_instant_on"], AdapterCapabilities)
    assert "dev/test only" in caps["mock"].notes.lower()
    assert "branch a" in caps["hpe_instant_on"].notes.lower()
    assert "3.4.2.0" in caps["hpe_instant_on"].notes
    assert caps["hpe_instant_on"].supports_radius_accounting is True
    assert "HTML_FORM_POST" in caps["hpe_instant_on"].auth_mechanisms
    assert "RADIUS_AUTH" in caps["hpe_instant_on"].auth_mechanisms

    with pytest.raises(AdapterIntegrationError):
        registry.get("nonexistent_vendor")


def test_mock_adapter_contract_methods() -> None:
    adapter = MockAdapter()
    entry = adapter.parse_entry_request(
        {
            "ap_id": "mock-ap-01",
            "grant_url": "https://mock-ap.local/grant",
            "client_mac": "02:00:00:00:00:01",
            "session_ref": "ref-123",
            "project_id": "proj-demo-b",  # Should be ignored
        },
        {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"},
    )
    assert entry.vendor == "mock"
    assert entry.ap_identifier == "mock-ap-01"
    assert entry.os_hint == "iOS"
    assert "project_id" not in entry.extra_params

    validated = adapter.validate_grant_target(entry, ["mock-ap.local"])
    assert validated == ValidatedGrantTarget(
        target_url="https://mock-ap.local/grant",
        allowed_host="mock-ap.local",
    )

    grant = adapter.build_grant_action(
        "tok-abc",
        entry,
        validated,
        {"allowed_grant_hosts": ["mock-ap.local"]},
    )
    assert isinstance(grant, GrantAction)
    assert grant.action_type == "HTTP_REDIRECT"
    assert grant.redirect_url is not None
    assert grant.redirect_url.startswith("https://mock-ap.local/grant?")
    assert "session_token=tok-abc" in grant.redirect_url
    assert grant.correlation_key == "mock-ref-123"

    decline = adapter.build_decline_action("tok-abc", entry)
    assert decline == DeclineAction(message_code="GUEST_DECLINED", retry_url=None)

    keys = adapter.extract_reconciliation_keys(entry, grant)
    assert keys == {
        "ap_identifier": "mock-ap-01",
        "vendor_session_ref": "ref-123",
        "correlation_key": "mock-ref-123",
    }


def test_mock_ap_grant_endpoint_modes(client) -> None:
    ok_resp = client.get(
        "/mock-ap/grant",
        params={"session_token": "t1", "correlation_key": "c1", "ap_id": "mock-ap-01"},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["status"] == "granted"

    deny_resp = client.get(
        "/mock-ap/grant",
        params={"ap_id": "mock-ap-01", "sim_result": "deny"},
    )
    assert deny_resp.status_code == 403
    assert deny_resp.json()["status"] == "denied"

    timeout_resp = client.get(
        "/mock-ap/grant",
        params={"ap_id": "mock-ap-01", "sim_result": "timeout"},
    )
    assert timeout_resp.status_code == 504
    assert timeout_resp.json()["status"] == "timeout"


def test_hpe_instant_on_branch_a_adapter_parses_and_builds_grant_form() -> None:
    adapter = HpeInstantOnAdapter()

    # Valid AP22 3.4.2.0 redirect query params (synthetic test MACs only)
    entry = adapter.parse_entry_request(
        {
            "cmd": "login",
            "mac": "02:00:00:00:00:01",
            "network": "Guest-Lab",
            "ip": "172.16.0.30",
            "apmac": "02:aa:bb:11:22:33",
            "site": "CTIN-SmartWiFi-Lab",
            "post": "captive-2022.aio.cloudauth.net",
            "url": "http://neverssl.com/",
        },
        {"User-Agent": "Mozilla/5.0 (Linux; Android 14)"},
    )
    assert entry.vendor == "hpe_instant_on"
    assert entry.ap_identifier == "CTIN-SmartWiFi-Lab::Guest-Lab"
    assert entry.ssid == "Guest-Lab"
    assert entry.client_mac == "02:00:00:00:00:01"
    assert entry.client_ip == "172.16.0.30"
    assert entry.raw_grant_target == "https://captive-2022.aio.cloudauth.net/cgi-bin/login"
    assert entry.user_continue_url == "http://neverssl.com/"
    assert entry.os_hint == "Android"
    assert entry.extra_params["ap_mac_masked"] == "02:aa:bb:xx:xx:xx"
    assert "02:aa:bb:11:22:33" not in str(entry.extra_params)
    assert "02:00:00:00:00:01" not in str(entry.extra_params)

    # Validation failures (400)
    with pytest.raises(AdapterValidationError):
        adapter.parse_entry_request({"post": "captive-2022.aio.cloudauth.net"}, {})
    with pytest.raises(AdapterValidationError):
        adapter.parse_entry_request({"network": "Guest-Lab"}, {})
    with pytest.raises(AdapterValidationError):
        adapter.parse_entry_request(
            {"cmd": "logout", "network": "Guest-Lab", "post": "captive-2022.aio.cloudauth.net"},
            {},
        )

    # Open Redirect / host whitelist enforcement (403)
    for bad_post in (
        "evil.example",
        "http://captive-2022.aio.cloudauth.net",
        "captive-2022.aio.cloudauth.net@evil.example",
        "captive-2022.aio.cloudauth.net.evil.example",
    ):
        bad_entry = adapter.parse_entry_request(
            {"cmd": "login", "network": "Guest-Lab", "post": bad_post},
            {},
        )
        with pytest.raises(InvalidGrantTargetError):
            adapter.validate_grant_target(bad_entry, ["captive-2022.aio.cloudauth.net"])

    validated = adapter.validate_grant_target(entry, ["captive-2022.aio.cloudauth.net"])
    assert validated == ValidatedGrantTarget(
        target_url="https://captive-2022.aio.cloudauth.net/cgi-bin/login",
        allowed_host="captive-2022.aio.cloudauth.net",
    )

    grant = adapter.build_grant_action(
        "tok-abcdef1234567890xyz",
        entry,
        validated,
        {"allowed_grant_hosts": ["captive-2022.aio.cloudauth.net"]},
    )
    assert grant.action_type == "HTML_FORM_POST"
    assert grant.form_action_url == "https://captive-2022.aio.cloudauth.net/cgi-bin/login"
    assert grant.form_fields["cmd"] == "authenticate"
    assert grant.form_fields["user"].startswith("ctin-")
    assert grant.form_fields["password"] == "tok-abcdef1234567890xyz"
    assert grant.form_fields["url"] == "http://neverssl.com/"
    assert grant.correlation_key == grant.radius_username

    # Unsafe continue URLs must be stripped
    unsafe_entry = EntryContext(
        vendor="hpe_instant_on",
        ap_identifier="CTIN-SmartWiFi-Lab::Guest-Lab",
        client_mac=None,
        client_ip=None,
        ssid="Guest-Lab",
        raw_grant_target="https://captive-2022.aio.cloudauth.net/cgi-bin/login",
        user_continue_url="javascript:alert(1)",
        vendor_session_ref=None,
        os_hint="iOS",
        extra_params={"ap_mac_masked": "02:aa:bb:xx:xx:xx", "site": "CTIN-SmartWiFi-Lab"},
    )
    unsafe_grant = adapter.build_grant_action(
        "tok-abcdef1234567890xyz",
        unsafe_entry,
        validated,
        {"allowed_grant_hosts": ["captive-2022.aio.cloudauth.net"]},
    )
    assert "url" not in unsafe_grant.form_fields

    keys = adapter.extract_reconciliation_keys(entry, grant)
    assert keys["ap_identifier"] == "CTIN-SmartWiFi-Lab::Guest-Lab"
    assert keys["ap_mac_masked"] == "02:aa:bb:xx:xx:xx"
    assert keys["correlation_key"] == grant.correlation_key
    assert "02:aa:bb:11:22:33" not in str(keys)


def test_zero_vendor_branching_in_routers_and_services() -> None:
    """Ensure FastAPI routers & core PortalService contain NO `if vendor == ...` branching."""
    root = Path(__file__).resolve().parent.parent
    checked_files = [
        root / "app" / "routers" / "portal.py",
        root / "app" / "services" / "portal_service.py",
    ]
    for path in checked_files:
        source = path.read_text(encoding="utf-8")
        assert "hpe_instant_on" not in source, f"Vendor name leaked into {path}"
        assert '"mock"' not in source and "'mock'" not in source, f"Vendor name leaked into {path}"

        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare):
                left_src = ast.unparse(node.left)
                assert "vendor" not in left_src or "DeploymentSite.vendor" in left_src, (
                    f"Unexpected vendor comparison `{ast.unparse(node)}` in {path}"
                )
