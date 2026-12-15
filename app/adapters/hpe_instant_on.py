"""HpeInstantOnAdapter for HPE Networking Instant On AP22 (firmware 3.4.2.0, Branch A).

LAB-VERIFIED HARDWARE & EXTERNAL CAPTIVE PORTAL CAPTURE (15/12/2026):
- Device: HPE Networking Instant On AP22 (APIN0505 / SKU R4W02A / S/N CNTGKPP0G4)
- Firmware runtime: 3.4.2.0, Uplink: CTIN-HCM-CORE.ctin.vn
- Mode: Guest Portal Type: External, Guest Authentication + RADIUS (Branch A)
- Query parameters emitted by AP22 3.4.2.0:
    cmd=login, mac=<client_mac>, network=<ssid>, ip=<client_ip>,
    apmac=<ap_eth_mac>, site=<cloud_portal_site>, post=<grant_host>, url=<continue_url>
- Grant endpoint: https://<post>/cgi-bin/login (HTML_FORM_POST: cmd=authenticate, user, password)
"""

from __future__ import annotations

import re
from typing import Any, Mapping

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
)
from app.adapters.errors import AdapterValidationError
from app.adapters.validation import detect_os_family, validate_https_grant_target

_MALFORMED_HOST_MARKERS = ("/", "\\", "@", "\r", "\n", "\t", "\x00", " ")
_HEX_RE = re.compile(r"[^0-9a-fA-F]")


def _mask_mac_oui(raw_mac: str | None) -> str | None:
    """Redact the host portion of a MAC address, keeping only the 3-byte OUI prefix."""
    if not raw_mac:
        return None
    hex_only = _HEX_RE.sub("", raw_mac).lower()
    if len(hex_only) < 6:
        return None
    return f"{hex_only[0:2]}:{hex_only[2:4]}:{hex_only[4:6]}:xx:xx:xx"


def _build_raw_grant_target(raw_post: str) -> str:
    """Convert bare `post` hostname from AP22 to HTTPS login URL, preserving malformed input for 403."""
    if "://" in raw_post or any(ch in raw_post for ch in _MALFORMED_HOST_MARKERS):
        return raw_post
    return f"https://{raw_post}/cgi-bin/login"


def _safe_continue_url(raw_url: str | None) -> str | None:
    """Allow only clean http/https continue URLs without control characters."""
    if not raw_url:
        return None
    cleaned = raw_url.strip()
    if not cleaned or any(ch in cleaned for ch in ("\r", "\n", "\x00")):
        return None
    lower = cleaned.lower()
    if lower.startswith("http://") or lower.startswith("https://"):
        return cleaned
    return None


class HpeInstantOnAdapter:
    """Production PoC Branch A adapter for HPE Networking Instant On AP22 (3.4.2.0)."""

    vendor_code: str = "hpe_instant_on"

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(
            vendor=self.vendor_code,
            auth_mechanisms=("HTML_FORM_POST", "RADIUS_AUTH"),
            supports_session_expiry_sync=True,
            supports_radius_accounting=True,
            requires_browser_grant_hop=True,
            notes=(
                "Lab-verified on HPE Networking Instant On AP22 (CNTGKPP0G4, firmware 3.4.2.0): "
                "Branch A External Captive Portal HTML_FORM_POST + FreeRADIUS UDP 1812/1813 "
                "Auth/Accounting (RFC 2865/2866)."
            ),
        )

    def parse_entry_request(
        self,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
    ) -> EntryContext:
        cmd = (query_params.get("cmd") or "").strip().lower()
        if cmd and cmd != "login":
            raise AdapterValidationError(
                "invalid_cmd",
                "Unsupported HPE Instant On 'cmd' query parameter.",
            )

        network = (query_params.get("network") or "").strip()
        if not network:
            raise AdapterValidationError(
                "missing_network",
                "Required HPE Instant On query parameter 'network' (SSID) is missing.",
            )

        raw_post = query_params.get("post") or ""
        if not raw_post.strip():
            raise AdapterValidationError(
                "missing_post_target",
                "Required HPE Instant On query parameter 'post' is missing.",
            )

        site = (query_params.get("site") or "").strip()
        ap_identifier = f"{site}::{network}" if site else network

        client_mac = (query_params.get("mac") or "").strip().lower() or None
        client_ip = (query_params.get("ip") or "").strip() or None
        ap_mac_masked = _mask_mac_oui(query_params.get("apmac"))
        user_continue_url = (query_params.get("url") or "").strip() or None

        # Never place raw `mac` or raw `apmac` into extra_params (persisted to JSONB).
        extra_params: dict[str, str] = {}
        if cmd:
            extra_params["cmd"] = cmd
        if site:
            extra_params["site"] = site
        if ap_mac_masked:
            extra_params["ap_mac_masked"] = ap_mac_masked

        user_agent = headers.get("user-agent") or headers.get("User-Agent")
        return EntryContext(
            vendor=self.vendor_code,
            ap_identifier=ap_identifier,
            client_mac=client_mac,
            client_ip=client_ip,
            ssid=network,
            raw_grant_target=_build_raw_grant_target(raw_post),
            user_continue_url=user_continue_url,
            vendor_session_ref=None,
            os_hint=detect_os_family(user_agent),
            extra_params=extra_params,
        )

    def validate_grant_target(
        self,
        entry: EntryContext,
        allowed_grant_hosts: list[str],
    ) -> ValidatedGrantTarget:
        return validate_https_grant_target(entry.raw_grant_target, allowed_grant_hosts)

    def build_grant_action(
        self,
        session_token: str,
        entry: EntryContext,
        validated_target: ValidatedGrantTarget,
        site_config: Mapping[str, Any],
    ) -> GrantAction:
        allowed_hosts = site_config.get("allowed_grant_hosts") or [validated_target.allowed_host]
        validate_https_grant_target(validated_target.target_url, allowed_hosts)

        radius_username = f"ctin-{session_token[:16]}"
        form_fields: dict[str, str] = {
            "cmd": "authenticate",
            "user": radius_username,
            "password": session_token,
        }
        safe_url = _safe_continue_url(entry.user_continue_url)
        if safe_url:
            form_fields["url"] = safe_url

        return GrantAction(
            action_type="HTML_FORM_POST",
            form_action_url=validated_target.target_url,
            form_fields=form_fields,
            radius_username=radius_username,
            correlation_key=radius_username,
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
        if entry.ssid:
            keys["ssid"] = entry.ssid
        if "ap_mac_masked" in entry.extra_params:
            keys["ap_mac_masked"] = entry.extra_params["ap_mac_masked"]
        if "site" in entry.extra_params:
            keys["site"] = entry.extra_params["site"]
        if grant_action and grant_action.correlation_key:
            keys["correlation_key"] = grant_action.correlation_key
        return keys
