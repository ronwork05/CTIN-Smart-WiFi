"""Vendor-agnostic Captive Portal orchestrator delegating state to PortalRepository."""

from __future__ import annotations

import logging
import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from sqlalchemy.orm import Session

from app.adapters.base import DeclineAction, EntryContext, GrantAction, VendorAdapter
from app.adapters.errors import (
    AdapterError,
    AdapterIntegrationError,
    AdapterValidationError,
    InvalidGrantTargetError,
)
from app.adapters.registry import AdapterRegistry
from app.adapters.validation import detect_os_family, validate_https_grant_target
from app.db.models import AuditEventType, SessionStatus
from app.db.repositories import PortalRepository, TransitionOutcome
from app.logging_config import hash_client_mac

logger = logging.getLogger("ctin.portal.service")


@dataclass(frozen=True)
class PortalEntryResult:
    """Data returned to render the captive portal splash page."""

    session_id: uuid.UUID
    session_token: str
    vendor: str
    project_code: str
    project_name: str
    portal_title: str
    terms_text: str
    brand_color: str
    site_code: str
    site_name: str
    expires_at: datetime


@dataclass(frozen=True)
class DecisionResult:
    """Result of handling a guest's consent or decline decision."""

    outcome: str  # "grant_initiated" | "declined"
    session_id: uuid.UUID
    vendor: str
    project_code: str
    site_code: str
    grant_action: GrantAction | None = None
    decline_action: DeclineAction | None = None


class PortalService:
    """Core Captive Portal orchestration strictly decoupled from vendor specifics."""

    def __init__(
        self,
        db: Session,
        registry: AdapterRegistry,
        mac_hash_secret: str = "dev-only-insecure-salt-change-me",
    ) -> None:
        self._repo = PortalRepository(db)
        self._registry = registry
        self._mac_hash_secret = mac_hash_secret

    def handle_entry(
        self,
        vendor_code: str,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
        request_id: str | None = None,
    ) -> PortalEntryResult:
        """Parse entry params via VendorAdapter, resolve tenant server-side, create INIT session."""
        os_fallback = detect_os_family(headers.get("user-agent") or headers.get("User-Agent"))
        try:
            adapter: VendorAdapter = self._registry.get(vendor_code)
        except AdapterError as exc:
            safe_vendor = (vendor_code or "unknown").strip()[:64] or "unknown"
            self._repo.record_audit_best_effort(
                vendor=safe_vendor,
                event_type=AuditEventType.ERROR,
                os_family=os_fallback,
                metadata_json={"error_code": exc.error_code, "stage": "resolve_adapter"},
            )
            logger.warning(
                "Portal entry rejected due to unregistered vendor adapter",
                extra={
                    "event": "portal_adapter_error",
                    "vendor": safe_vendor,
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise

        try:
            entry = adapter.parse_entry_request(query_params, headers)
        except AdapterError as exc:
            self._repo.record_audit_best_effort(
                vendor=adapter.vendor_code,
                event_type=AuditEventType.ERROR,
                os_family=os_fallback,
                metadata_json={"error_code": exc.error_code, "stage": "parse_entry_request"},
            )
            logger.warning(
                "Portal entry rejected during adapter parsing",
                extra={
                    "event": "portal_entry_error",
                    "vendor": adapter.vendor_code,
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise

        client_mac_hash = hash_client_mac(entry.client_mac, self._mac_hash_secret)
        os_family = entry.os_hint or os_fallback

        resolved = self._repo.resolve_active_site(adapter.vendor_code, entry.ap_identifier)
        if resolved is None:
            self._repo.record_audit_best_effort(
                vendor=adapter.vendor_code,
                event_type=AuditEventType.ERROR,
                ap_mac=entry.ap_identifier,
                client_mac_hash=client_mac_hash,
                os_family=os_family,
                metadata_json={
                    "error_code": "site_not_found",
                    "ap_identifier": entry.ap_identifier,
                },
            )
            logger.warning(
                "Deployment site resolution failed (Fail-Closed)",
                extra={
                    "event": "portal_site_not_found",
                    "vendor": adapter.vendor_code,
                    "ap_mac": entry.ap_identifier,
                    "client_mac_hash": client_mac_hash,
                    "error_code": "site_not_found",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "site_not_found",
                "Unknown or inactive deployment site.",
            )

        site, project = resolved

        try:
            validated_target = adapter.validate_grant_target(
                entry, list(site.allowed_grant_hosts or [])
            )
        except AdapterError as exc:
            self._repo.record_audit_best_effort(
                vendor=adapter.vendor_code,
                event_type=AuditEventType.ERROR,
                project_id=project.id,
                site_id=site.id,
                ap_mac=entry.ap_identifier,
                client_mac_hash=client_mac_hash,
                os_family=os_family,
                metadata_json={"error_code": exc.error_code, "stage": "validate_grant_target"},
            )
            logger.warning(
                "Grant target rejected by whitelist check (Open Redirect protection)",
                extra={
                    "event": "portal_invalid_grant_target",
                    "vendor": adapter.vendor_code,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "ap_mac": entry.ap_identifier,
                    "client_mac_hash": client_mac_hash,
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise

        now_utc = datetime.now(timezone.utc)
        expires_at = now_utc + timedelta(seconds=site.login_ttl_seconds)
        session_token = secrets.token_urlsafe(32)
        reconcile_keys = adapter.extract_reconciliation_keys(entry, None)

        portal_session = self._repo.create_session_with_impression(
            session_token=session_token,
            project_id=project.id,
            site_id=site.id,
            vendor=adapter.vendor_code,
            client_mac_hash=client_mac_hash,
            ap_mac=entry.ap_identifier,
            os_family=os_family,
            validated_grant_url=validated_target.target_url,
            entry_metadata_json={
                "ap_identifier": entry.ap_identifier,
                "ssid": entry.ssid,
                "user_continue_url": entry.user_continue_url,
                "vendor_session_ref": entry.vendor_session_ref,
                "extra_params": dict(entry.extra_params),
            },
            expires_at=expires_at,
            reconciliation_keys=reconcile_keys,
            now_utc=now_utc,
        )

        logger.info(
            "Portal session initialized and impression recorded",
            extra={
                "event": "portal_impression",
                "session_id": str(portal_session.id),
                "correlation_key": reconcile_keys.get("correlation_key"),
                "vendor": adapter.vendor_code,
                "project_code": project.code,
                "site_code": site.site_code,
                "ap_mac": entry.ap_identifier,
                "client_mac_hash": client_mac_hash,
                "request_id": request_id,
            },
        )

        return PortalEntryResult(
            session_id=portal_session.id,
            session_token=session_token,
            vendor=adapter.vendor_code,
            project_code=project.code,
            project_name=project.name,
            portal_title=project.portal_title,
            terms_text=project.terms_text,
            brand_color=project.brand_color,
            site_code=site.site_code,
            site_name=site.site_name,
            expires_at=expires_at,
        )

    def handle_decision(
        self,
        session_token: str,
        decision: str,
        request_id: str | None = None,
    ) -> DecisionResult:
        """Atomically transition INIT -> CONSENTED/DECLINED and build vendor action."""
        clean_token = (session_token or "").strip()
        if not clean_token:
            self._repo.record_audit_best_effort(
                vendor="unknown",
                event_type=AuditEventType.ERROR,
                metadata_json={
                    "error_code": "missing_session_token",
                    "stage": "handle_decision",
                },
            )
            logger.warning(
                "Decision rejected due to missing session token (Fail-Closed)",
                extra={
                    "event": "portal_decision_validation_error",
                    "error_code": "missing_session_token",
                    "request_id": request_id,
                },
            )
            raise AdapterValidationError(
                "missing_session_token",
                "Session token is required.",
            )

        clean_decision = (decision or "").strip().lower()
        if clean_decision not in {"consent", "decline"}:
            self._repo.record_audit_best_effort(
                vendor="unknown",
                event_type=AuditEventType.ERROR,
                metadata_json={
                    "error_code": "invalid_decision",
                    "stage": "handle_decision",
                },
            )
            logger.warning(
                "Decision rejected due to invalid decision value (Fail-Closed)",
                extra={
                    "event": "portal_decision_validation_error",
                    "error_code": "invalid_decision",
                    "request_id": request_id,
                },
            )
            raise AdapterValidationError(
                "invalid_decision",
                "Decision must be 'consent' or 'decline'.",
            )

        target_status = (
            SessionStatus.CONSENTED if clean_decision == "consent" else SessionStatus.DECLINED
        )
        transition = self._repo.transition_init_atomic(
            session_token=clean_token,
            target_status=target_status,
        )

        if transition.outcome == TransitionOutcome.NOT_FOUND:
            self._repo.record_audit_best_effort(
                vendor="unknown",
                event_type=AuditEventType.ERROR,
                metadata_json={
                    "error_code": "invalid_session",
                    "stage": "handle_decision",
                },
            )
            logger.warning(
                "Decision attempted for unknown session token (Fail-Closed)",
                extra={
                    "event": "portal_unknown_session",
                    "error_code": "invalid_session",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "invalid_session",
                "Invalid or unknown portal session.",
            )

        if transition.outcome == TransitionOutcome.EXPIRED:
            assert transition.session is not None
            logger.info(
                "Portal session expired before decision (Fail-Closed)",
                extra={
                    "event": "portal_session_expired",
                    "session_id": str(transition.session.id),
                    "vendor": transition.session.vendor,
                    "ap_mac": transition.session.ap_mac,
                    "client_mac_hash": transition.session.client_mac_hash,
                    "error_code": "session_expired",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "session_expired",
                "Portal session has expired. Please reconnect to start a new session.",
            )

        if transition.outcome == TransitionOutcome.REPLAY:
            assert transition.session is not None
            logger.warning(
                "Session token replay blocked (Fail-Closed)",
                extra={
                    "event": "portal_session_replay",
                    "session_id": str(transition.session.id),
                    "vendor": transition.session.vendor,
                    "ap_mac": transition.session.ap_mac,
                    "client_mac_hash": transition.session.client_mac_hash,
                    "error_code": "session_replay",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "session_replay",
                "Portal session has already been used or closed.",
            )

        portal_session = transition.session
        if portal_session is None:
            raise AdapterIntegrationError("session_lookup_failed", "Session lookup failed.")

        tenant = self._repo.get_tenant_context(portal_session.project_id, portal_session.site_id)
        if tenant is None:
            raise AdapterIntegrationError(
                "tenant_lookup_failed",
                "Associated project or site could not be loaded.",
            )
        project, site = tenant

        adapter = self._registry.get(portal_session.vendor)
        meta = portal_session.entry_metadata_json or {}
        entry_ctx = EntryContext(
            vendor=portal_session.vendor,
            ap_identifier=meta.get("ap_identifier") or portal_session.ap_mac or "",
            client_mac=None,  # Raw client MAC is never persisted or replayed
            client_ip=None,
            ssid=meta.get("ssid"),
            raw_grant_target=portal_session.validated_grant_url,
            user_continue_url=meta.get("user_continue_url"),
            vendor_session_ref=meta.get("vendor_session_ref"),
            os_hint=portal_session.os_family,
            extra_params=meta.get("extra_params") or {},
        )

        if clean_decision == "decline":
            decline_action = adapter.build_decline_action(portal_session.session_token, entry_ctx)
            self._repo.record_audit_event(
                session_id=portal_session.id,
                project_id=project.id,
                site_id=site.id,
                vendor=portal_session.vendor,
                event_type=AuditEventType.DECLINE,
                ap_mac=portal_session.ap_mac,
                client_mac_hash=portal_session.client_mac_hash,
                os_family=portal_session.os_family,
                metadata_json={"message_code": decline_action.message_code},
            )
            logger.info(
                "Guest declined portal terms (Fail-Closed)",
                extra={
                    "event": "portal_declined",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "ap_mac": portal_session.ap_mac,
                    "client_mac_hash": portal_session.client_mac_hash,
                    "request_id": request_id,
                },
            )
            return DecisionResult(
                outcome="declined",
                session_id=portal_session.id,
                vendor=portal_session.vendor,
                project_code=project.code,
                site_code=site.site_code,
                decline_action=decline_action,
            )

        # Persist CONSENT audit event immediately after atomic INIT -> CONSENTED
        self._repo.record_audit_event(
            session_id=portal_session.id,
            project_id=project.id,
            site_id=site.id,
            vendor=portal_session.vendor,
            event_type=AuditEventType.CONSENT,
            ap_mac=portal_session.ap_mac,
            client_mac_hash=portal_session.client_mac_hash,
            os_family=portal_session.os_family,
            metadata_json={},
        )

        try:
            validated_target = adapter.validate_grant_target(
                entry_ctx, list(site.allowed_grant_hosts or [])
            )
            site_config: dict[str, Any] = {
                "project_code": project.code,
                "site_code": site.site_code,
                "ssid_name": site.ssid_name,
                "allowed_grant_hosts": list(site.allowed_grant_hosts or []),
                "login_ttl_seconds": site.login_ttl_seconds,
            }
            grant_action = adapter.build_grant_action(
                portal_session.session_token,
                entry_ctx,
                validated_target,
                site_config,
            )

            # Defense-in-depth Open Redirect validation on adapter output URLs
            if grant_action.redirect_url:
                validate_https_grant_target(
                    grant_action.redirect_url,
                    list(site.allowed_grant_hosts or []),
                )
            if grant_action.form_action_url:
                validate_https_grant_target(
                    grant_action.form_action_url,
                    list(site.allowed_grant_hosts or []),
                )

            reconcile_keys = adapter.extract_reconciliation_keys(entry_ctx, grant_action)
            updated = self._repo.transition_consented_to_grant_initiated(
                portal_session=portal_session,
                correlation_key=grant_action.correlation_key or None,
                metadata_json={
                    "action_type": grant_action.action_type,
                    "reconciliation_keys": reconcile_keys,
                },
            )
            if not updated:
                raise AdapterIntegrationError(
                    "grant_state_conflict",
                    "Could not transition CONSENTED session to GRANT_INITIATED.",
                )

            logger.info(
                "Grant action initiated for consented session",
                extra={
                    "event": "portal_grant_initiated",
                    "session_id": str(portal_session.id),
                    "correlation_key": grant_action.correlation_key or None,
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "ap_mac": portal_session.ap_mac,
                    "client_mac_hash": portal_session.client_mac_hash,
                    "request_id": request_id,
                },
            )
            return DecisionResult(
                outcome="grant_initiated",
                session_id=portal_session.id,
                vendor=portal_session.vendor,
                project_code=project.code,
                site_code=site.site_code,
                grant_action=grant_action,
            )

        except AdapterError as exc:
            self._repo.mark_session_error(portal_session=portal_session, error_code=exc.error_code)
            logger.error(
                "Grant generation failed (Fail-Closed)",
                extra={
                    "event": "portal_grant_error",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "ap_mac": portal_session.ap_mac,
                    "client_mac_hash": portal_session.client_mac_hash,
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise
        except Exception as exc:
            self._repo.mark_session_error(
                portal_session=portal_session, error_code="grant_unexpected_error"
            )
            logger.exception(
                "Unexpected error during grant generation (Fail-Closed)",
                extra={
                    "event": "portal_grant_unexpected_error",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "ap_mac": portal_session.ap_mac,
                    "client_mac_hash": portal_session.client_mac_hash,
                    "error_code": "grant_unexpected_error",
                    "request_id": request_id,
                },
            )
            raise AdapterIntegrationError(
                "grant_unexpected_error",
                "Portal could not complete grant generation safely.",
            ) from exc
