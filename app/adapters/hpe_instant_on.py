"""HpeInstantOnAdapter stub for HPE Networking Instant On AP22 (HPE Instant On Cloud Portal).

DEFERRED / PENDING LAB VERIFICATION & PO APPROVAL (DO NOT FABRICATE):
- AP22 hardware SKU / hardware revision / exact firmware version
- HPE Instant On Cloud Portal management mode (Private Network Mode vs Router Mode)
- Guest SSID / Guest VLAN ID and internal network firewall isolation rules
- Minimal Walled Garden (Allowed Domains) list
- Verification that Fail-Open / Bypass is disabled on AP22
- Exact External Captive Portal redirect query parameter names on AP22 firmware
- Final grant mechanism: RADIUS (UDP 1812/1813, RFC 2865/2866) vs browser-driven grant
"""

from __future__ import annotations

from typing import Any, Mapping

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
)
from app.adapters.errors import AdapterIntegrationError
from app.adapters.validation import validate_https_grant_target


class HpeInstantOnAdapter:
    """Clean Fail-Closed stub for HPE Networking Instant On AP22."""

    vendor_code: str = "hpe_instant_on"

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(
            vendor=self.vendor_code,
            auth_mechanisms=(),
            supports_session_expiry_sync=False,
            supports_radius_accounting=False,
            requires_browser_grant_hop=False,
            notes=(
                "TBD: Pending lab verification on HPE Networking Instant On AP22 "
                "(HPE Instant On Cloud Portal) and PO approval for AAA/redirect params."
            ),
        )

    def parse_entry_request(
        self,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
    ) -> EntryContext:
        # TBD (pending lab verification): Exact AP22 External Captive Portal query parameters
        # must be captured from real lab hardware before implementing parser mapping.
        raise AdapterIntegrationError(
            "hpe_instant_on_unverified",
            "HPE Instant On AP22 entry parameters are pending lab verification and PO approval.",
        )

    def validate_grant_target(
        self,
        entry: EntryContext,
        allowed_grant_hosts: list[str],
    ) -> ValidatedGrantTarget:
        # Enforce strict HTTPS + allowed_grant_hosts whitelist from day one.
        return validate_https_grant_target(entry.raw_grant_target, allowed_grant_hosts)

    def build_grant_action(
        self,
        session_token: str,
        entry: EntryContext,
        validated_target: ValidatedGrantTarget,
        site_config: Mapping[str, Any],
    ) -> GrantAction:
        # TBD (pending lab verification): Final grant mechanism (RADIUS UDP 1812/1813 vs
        # browser-driven redirect/form) will be implemented after Week 2 lab verification & PO approval.
        raise AdapterIntegrationError(
            "hpe_instant_on_unverified",
            "HPE Instant On AP22 grant mechanism is pending lab verification and PO approval.",
        )

    def build_decline_action(
        self,
        session_token: str,
        entry: EntryContext,
    ) -> DeclineAction:
        return DeclineAction(message_code="GUEST_DECLINED", retry_url=None)

    def extract_reconciliation_keys(
        self,
        entry: EntryContext,
        grant_action: GrantAction | None,
    ) -> dict[str, str]:
        keys: dict[str, str] = {"ap_identifier": entry.ap_identifier}
        if entry.vendor_session_ref:
            keys["vendor_session_ref"] = entry.vendor_session_ref
        if grant_action and grant_action.correlation_key:
            keys["correlation_key"] = grant_action.correlation_key
        return keys
