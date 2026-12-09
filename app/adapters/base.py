"""VendorAdapter Protocol and immutable dataclasses matching Planning/03-adapter-contract.md.

Designed to remain stable across PoC (`hpe_instant_on`, `mock`) and future MVP vendors
(e.g. Ruckus, Ubiquiti UniFi, MikroTik, TP-Link, Meganet, Zebra) without modifying
the core state machine or repository.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Mapping, Protocol, runtime_checkable

ActionType = Literal["HTTP_REDIRECT", "HTML_FORM_POST", "RADIUS_AUTH"]


@dataclass(frozen=True)
class EntryContext:
    """Normalized context parsed from an AP/Captive Portal entry request."""

    vendor: str
    ap_identifier: str
    client_mac: str | None
    client_ip: str | None
    ssid: str | None
    raw_grant_target: str | None
    user_continue_url: str | None
    vendor_session_ref: str | None
    os_hint: str | None
    extra_params: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidatedGrantTarget:
    """Grant target URL verified against HTTPS scheme and site host whitelist."""

    target_url: str
    allowed_host: str


@dataclass(frozen=True)
class GrantAction:
    """Instruction returned to PortalService/FastAPI to complete the grant step."""

    action_type: ActionType
    redirect_url: str | None = None
    form_action_url: str | None = None
    form_fields: Mapping[str, str] = field(default_factory=dict)
    radius_username: str | None = None
    correlation_key: str = ""


@dataclass(frozen=True)
class DeclineAction:
    """Safe response returned when a guest declines portal terms (Fail-Closed)."""

    message_code: str
    retry_url: str | None = None


@dataclass(frozen=True)
class AdapterCapabilities:
    """Adapter operational capabilities for the PoC/MVP support matrix."""

    vendor: str
    auth_mechanisms: tuple[str, ...]
    supports_session_expiry_sync: bool
    supports_radius_accounting: bool
    requires_browser_grant_hop: bool
    notes: str = ""


@runtime_checkable
class VendorAdapter(Protocol):
    """Unified interface between core PortalService and network vendor adapters."""

    vendor_code: str

    def capabilities(self) -> AdapterCapabilities:
        """Return supported AAA/Captive Portal mechanisms for this adapter."""
        ...

    def parse_entry_request(
        self,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
    ) -> EntryContext:
        """Parse AP entry parameters into EntryContext or raise AdapterValidationError."""
        ...

    def validate_grant_target(
        self,
        entry: EntryContext,
        allowed_grant_hosts: list[str],
    ) -> ValidatedGrantTarget:
        """Verify HTTPS scheme and exact hostname against deployment_sites whitelist."""
        ...

    def build_grant_action(
        self,
        session_token: str,
        entry: EntryContext,
        validated_target: ValidatedGrantTarget,
        site_config: Mapping[str, Any],
    ) -> GrantAction:
        """Build grant action after atomic INIT -> CONSENTED transition."""
        ...

    def build_decline_action(
        self,
        session_token: str,
        entry: EntryContext,
    ) -> DeclineAction:
        """Build safe Fail-Closed decline response."""
        ...

    def extract_reconciliation_keys(
        self,
        entry: EntryContext,
        grant_action: GrantAction | None,
    ) -> dict[str, str]:
        """Extract non-secret reconciliation keys for audit_events & log matching."""
        ...
