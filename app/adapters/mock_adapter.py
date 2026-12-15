"""MockAdapter (dev/test only) — NOT counted toward real AP22 hardware gate."""

from __future__ import annotations

from typing import Any, Mapping
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from uuid import uuid4

from app.adapters.base import (
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
)
from app.adapters.errors import AdapterValidationError
from app.adapters.validation import detect_os_family, validate_https_grant_target

_ALLOWED_SIM_RESULTS = frozenset({"ok", "deny", "timeout"})


class MockAdapter:
    """Simulated Captive Portal adapter for local development and pytest regression."""

    vendor_code: str = "mock"

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(
            vendor=self.vendor_code,
            auth_mechanisms=("HTTP_REDIRECT", "HTML_FORM_POST"),
            supports_session_expiry_sync=False,
            supports_radius_accounting=False,
            requires_browser_grant_hop=True,
            notes="Dev/test only mock adapter. Does NOT count toward real AP22 hardware gate.",
        )

    def parse_entry_request(
        self,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
    ) -> EntryContext:
        ap_identifier = (query_params.get("ap_id") or "").strip()
        if not ap_identifier:
            raise AdapterValidationError(
                "missing_ap_id",
                "Required query parameter 'ap_id' is missing.",
            )

        raw_grant_target = query_params.get("grant_url") or ""
        if not raw_grant_target.strip():
            raise AdapterValidationError(
                "missing_grant_url",
                "Required query parameter 'grant_url' is missing.",
            )

        # Intentionally ignore any client-supplied project_id or site_id to prevent tampering.
        extra_params: dict[str, str] = {}
        sim_result = (query_params.get("sim_result") or "").strip().lower()
        if sim_result:
            if sim_result not in _ALLOWED_SIM_RESULTS:
                raise AdapterValidationError(
                    "invalid_sim_result",
                    "Query parameter 'sim_result' must be one of: ok, deny, timeout.",
                )
            extra_params["sim_result"] = sim_result

        user_agent = headers.get("user-agent") or headers.get("User-Agent")
        return EntryContext(
            vendor=self.vendor_code,
            ap_identifier=ap_identifier,
            client_mac=(query_params.get("client_mac") or "").strip() or None,
            client_ip=(query_params.get("client_ip") or "").strip() or None,
            ssid=(query_params.get("ssid") or "").strip() or None,
            raw_grant_target=raw_grant_target,
            user_continue_url=(query_params.get("continue_url") or "").strip() or None,
            vendor_session_ref=(query_params.get("session_ref") or "").strip() or None,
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
        correlation_key = (
            f"mock-{entry.vendor_session_ref}"
            if entry.vendor_session_ref
            else f"mock-{uuid4().hex[:12]}"
        )

        parsed = urlsplit(validated_target.target_url)
        existing_qs = dict(parse_qsl(parsed.query, keep_blank_values=False))
        existing_qs["session_token"] = session_token
        existing_qs["correlation_key"] = correlation_key
        existing_qs["ap_id"] = entry.ap_identifier
        if "sim_result" in entry.extra_params:
            existing_qs["sim_result"] = entry.extra_params["sim_result"]

        redirect_url = urlunsplit(
            (
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                urlencode(existing_qs),
                "",
            )
        )

        allowed_hosts = site_config.get("allowed_grant_hosts") or [validated_target.allowed_host]
        validate_https_grant_target(redirect_url, allowed_hosts)

        return GrantAction(
            action_type="HTTP_REDIRECT",
            redirect_url=redirect_url,
            correlation_key=correlation_key,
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
        keys: dict[str, str] = {
            "ap_identifier": entry.ap_identifier,
        }
        if entry.vendor_session_ref:
            keys["vendor_session_ref"] = entry.vendor_session_ref
        if grant_action and grant_action.correlation_key:
            keys["correlation_key"] = grant_action.correlation_key
        return keys
