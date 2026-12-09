"""Core Captive Portal orchestration service (vendor-agnostic, atomic, Fail-Closed)."""

from __future__ import annotations

import logging
import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from sqlalchemy import Update, func, select, update
from sqlalchemy.exc import SQLAlchemyError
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
from app.config import Settings
from app.db.models import (
    AuditEvent,
    AuditEventType,
    DeploymentSite,
    PortalSession,
    Project,
    SessionStatus,
)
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


def build_atomic_transition_stmt(
    session_token: str,
    target_status: SessionStatus,
    now_utc: datetime,
    is_postgres: bool,
) -> Update:
    """Build atomic UPDATE statement guarding INIT status and non-expired TTL.

    On PostgreSQL this compiles directly to:
      UPDATE portal_sessions SET status = ..., decided_at = now()
      WHERE session_token = ... AND status = 'INIT' AND expires_at > now()
    """
    db_now = func.now() if is_postgres else now_utc
    return (
        update(PortalSession)
        .where(
            PortalSession.session_token == session_token,
            PortalSession.status == SessionStatus.INIT.value,
            PortalSession.expires_at > db_now,
        )
        .values(
            status=target_status.value,
            decided_at=db_now,
        )
    )


class PortalService:
    """Executes portal entry and decision flows strictly through VendorAdapter."""

    def __init__(
        self,
        db: Session,
        registry: AdapterRegistry,
        settings: Settings,
    ) -> None:
        self._db = db
        self._registry = registry
        self._settings = settings

    def _is_postgres(self) -> bool:
        bind = self._db.get_bind()
        return bind is not None and bind.dialect.name == "postgresql"

    def _record_audit_best_effort(
        self,
        *,
        vendor: str,
        event_type: AuditEventType,
        session_id: uuid.UUID | None = None,
        project_id: uuid.UUID | None = None,
        site_id: uuid.UUID | None = None,
        ap_mac: str | None = None,
        client_mac_hash: str | None = None,
        os_family: str | None = None,
        correlation_key: str | None = None,
        metadata_json: dict[str, Any] | None = None,
    ) -> None:
        try:
            event = AuditEvent(
                session_id=session_id,
                project_id=project_id,
                site_id=site_id,
                vendor=vendor,
                event_type=event_type.value,
                ap_mac=ap_mac,
                client_mac_hash=client_mac_hash,
                os_family=os_family,
                correlation_key=correlation_key,
                metadata_json=metadata_json or {},
                timestamp_utc=datetime.now(timezone.utc),
            )
            self._db.add(event)
            self._db.commit()
        except SQLAlchemyError:
            self._db.rollback()

    def handle_entry(
        self,
        vendor_code: str,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
        request_id: str | None = None,
    ) -> PortalEntryResult:
        """Validate entry request via VendorAdapter, resolve tenant server-side, create INIT session."""
        adapter: VendorAdapter = self._registry.get(vendor_code)
        os_fallback = detect_os_family(headers.get("user-agent") or headers.get("User-Agent"))

        try:
            entry = adapter.parse_entry_request(query_params, headers)
        except AdapterError as exc:
            self._record_audit_best_effort(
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

        client_mac_hash = hash_client_mac(entry.client_mac, self._settings.mac_hash_secret)
        os_family = entry.os_hint or os_fallback

        row = self._db.execute(
            select(DeploymentSite, Project)
            .join(Project, DeploymentSite.project_id == Project.id)
            .where(
                DeploymentSite.vendor == adapter.vendor_code,
                DeploymentSite.ap_identifier == entry.ap_identifier,
                DeploymentSite.is_active.is_(True),
                Project.is_active.is_(True),
            )
        ).first()

        if row is None:
            self._record_audit_best_effort(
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
                    "error_code": "site_not_found",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "site_not_found",
                "Unknown or inactive deployment site.",
            )

        site, project = row

        try:
            validated_target = adapter.validate_grant_target(
                entry, list(site.allowed_grant_hosts or [])
            )
        except AdapterError as exc:
            self._record_audit_best_effort(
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
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise

        now_utc = datetime.now(timezone.utc)
        expires_at = now_utc + timedelta(seconds=site.login_ttl_seconds)
        session_token = secrets.token_urlsafe(32)
        reconcile_keys = adapter.extract_reconciliation_keys(entry, None)

        portal_session = PortalSession(
            session_token=session_token,
            project_id=project.id,
            site_id=site.id,
            vendor=adapter.vendor_code,
            status=SessionStatus.INIT.value,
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
            created_at=now_utc,
        )
        self._db.add(portal_session)
        self._db.flush()

        impression_event = AuditEvent(
            session_id=portal_session.id,
            project_id=project.id,
            site_id=site.id,
            vendor=adapter.vendor_code,
            event_type=AuditEventType.IMPRESSION.value,
            ap_mac=entry.ap_identifier,
            client_mac_hash=client_mac_hash,
            os_family=os_family,
            correlation_key=reconcile_keys.get("correlation_key"),
            metadata_json={"reconciliation_keys": reconcile_keys},
            timestamp_utc=now_utc,
        )
        self._db.add(impression_event)
        self._db.commit()

        logger.info(
            "Portal session initialized and impression recorded",
            extra={
                "event": "portal_impression",
                "session_id": str(portal_session.id),
                "correlation_key": reconcile_keys.get("correlation_key"),
                "vendor": adapter.vendor_code,
                "project_code": project.code,
                "site_code": site.site_code,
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
        """Atomically transition INIT -> CONSENTED/DECLINED, enforce anti-replay, execute grant/decline."""
        clean_token = (session_token or "").strip()
        if not clean_token:
            raise AdapterValidationError(
                "missing_session_token",
                "Session token is required.",
            )

        clean_decision = (decision or "").strip().lower()
        if clean_decision not in {"consent", "decline"}:
            raise AdapterValidationError(
                "invalid_decision",
                "Decision must be 'consent' or 'decline'.",
            )

        target_status = (
            SessionStatus.CONSENTED if clean_decision == "consent" else SessionStatus.DECLINED
        )
        now_utc = datetime.now(timezone.utc)
        stmt = build_atomic_transition_stmt(
            session_token=clean_token,
            target_status=target_status,
            now_utc=now_utc,
            is_postgres=self._is_postgres(),
        )
        result = self._db.execute(stmt)
        self._db.commit()

        if result.rowcount != 1:
            return self._handle_failed_atomic_transition(
                session_token=clean_token,
                now_utc=now_utc,
                request_id=request_id,
            )

        portal_session = self._db.scalar(
            select(PortalSession).where(PortalSession.session_token == clean_token)
        )
        if portal_session is None:
            raise AdapterIntegrationError("session_lookup_failed", "Session lookup failed.")

        project = self._db.get(Project, portal_session.project_id)
        site = self._db.get(DeploymentSite, portal_session.site_id)
        if project is None or site is None:
            raise AdapterIntegrationError(
                "tenant_lookup_failed",
                "Associated project or site could not be loaded.",
            )

        adapter = self._registry.get(portal_session.vendor)
        meta = portal_session.entry_metadata_json or {}
        entry_ctx = EntryContext(
            vendor=portal_session.vendor,
            ap_identifier=meta.get("ap_identifier") or portal_session.ap_mac or "",
            client_mac=None,  # Raw client MAC is never stored or replayed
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
            self._db.add(
                AuditEvent(
                    session_id=portal_session.id,
                    project_id=project.id,
                    site_id=site.id,
                    vendor=portal_session.vendor,
                    event_type=AuditEventType.DECLINE.value,
                    ap_mac=portal_session.ap_mac,
                    client_mac_hash=portal_session.client_mac_hash,
                    os_family=portal_session.os_family,
                    metadata_json={"message_code": decline_action.message_code},
                    timestamp_utc=datetime.now(timezone.utc),
                )
            )
            self._db.commit()

            logger.info(
                "Guest declined portal terms (Fail-Closed)",
                extra={
                    "event": "portal_declined",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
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

        # Persist CONSENT event immediately after atomic INIT -> CONSENTED transition
        self._db.add(
            AuditEvent(
                session_id=portal_session.id,
                project_id=project.id,
                site_id=site.id,
                vendor=portal_session.vendor,
                event_type=AuditEventType.CONSENT.value,
                ap_mac=portal_session.ap_mac,
                client_mac_hash=portal_session.client_mac_hash,
                os_family=portal_session.os_family,
                metadata_json={},
                timestamp_utc=datetime.now(timezone.utc),
            )
        )
        self._db.commit()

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
            self._db.execute(
                update(PortalSession)
                .where(
                    PortalSession.id == portal_session.id,
                    PortalSession.status == SessionStatus.CONSENTED.value,
                )
                .values(status=SessionStatus.GRANT_INITIATED.value)
            )
            self._db.add(
                AuditEvent(
                    session_id=portal_session.id,
                    project_id=project.id,
                    site_id=site.id,
                    vendor=portal_session.vendor,
                    event_type=AuditEventType.GRANT_INITIATED.value,
                    ap_mac=portal_session.ap_mac,
                    client_mac_hash=portal_session.client_mac_hash,
                    os_family=portal_session.os_family,
                    correlation_key=grant_action.correlation_key or None,
                    metadata_json={
                        "action_type": grant_action.action_type,
                        "reconciliation_keys": reconcile_keys,
                    },
                    timestamp_utc=datetime.now(timezone.utc),
                )
            )
            self._db.commit()

            logger.info(
                "Grant action initiated for consented session",
                extra={
                    "event": "portal_grant_initiated",
                    "session_id": str(portal_session.id),
                    "correlation_key": grant_action.correlation_key or None,
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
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
            self._mark_session_error(portal_session, project.id, site.id, exc.error_code)
            logger.error(
                "Grant generation failed (Fail-Closed)",
                extra={
                    "event": "portal_grant_error",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "error_code": exc.error_code,
                    "request_id": request_id,
                },
            )
            raise
        except Exception as exc:
            self._mark_session_error(portal_session, project.id, site.id, "grant_unexpected_error")
            logger.exception(
                "Unexpected error during grant generation (Fail-Closed)",
                extra={
                    "event": "portal_grant_unexpected_error",
                    "session_id": str(portal_session.id),
                    "vendor": portal_session.vendor,
                    "project_code": project.code,
                    "site_code": site.site_code,
                    "error_code": "grant_unexpected_error",
                    "request_id": request_id,
                },
            )
            raise AdapterIntegrationError(
                "grant_unexpected_error",
                "Portal could not complete grant generation safely.",
            ) from exc

    def _mark_session_error(
        self,
        portal_session: PortalSession,
        project_id: uuid.UUID,
        site_id: uuid.UUID,
        error_code: str,
    ) -> None:
        self._db.rollback()
        try:
            self._db.execute(
                update(PortalSession)
                .where(PortalSession.id == portal_session.id)
                .values(status=SessionStatus.ERROR.value)
            )
            self._db.add(
                AuditEvent(
                    session_id=portal_session.id,
                    project_id=project_id,
                    site_id=site_id,
                    vendor=portal_session.vendor,
                    event_type=AuditEventType.ERROR.value,
                    ap_mac=portal_session.ap_mac,
                    client_mac_hash=portal_session.client_mac_hash,
                    os_family=portal_session.os_family,
                    metadata_json={"error_code": error_code},
                    timestamp_utc=datetime.now(timezone.utc),
                )
            )
            self._db.commit()
        except SQLAlchemyError:
            self._db.rollback()

    def _handle_failed_atomic_transition(
        self,
        session_token: str,
        now_utc: datetime,
        request_id: str | None,
    ) -> DecisionResult:
        existing = self._db.scalar(
            select(PortalSession).where(PortalSession.session_token == session_token)
        )
        if existing is None:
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

        if existing.status == SessionStatus.INIT.value and existing.expires_at <= now_utc:
            self._db.execute(
                update(PortalSession)
                .where(
                    PortalSession.id == existing.id,
                    PortalSession.status == SessionStatus.INIT.value,
                )
                .values(status=SessionStatus.EXPIRED.value, decided_at=now_utc)
            )
            self._db.add(
                AuditEvent(
                    session_id=existing.id,
                    project_id=existing.project_id,
                    site_id=existing.site_id,
                    vendor=existing.vendor,
                    event_type=AuditEventType.EXPIRED.value,
                    ap_mac=existing.ap_mac,
                    client_mac_hash=existing.client_mac_hash,
                    os_family=existing.os_family,
                    metadata_json={"reason": "ttl_expired"},
                    timestamp_utc=now_utc,
                )
            )
            self._db.commit()
            logger.info(
                "Portal session expired before decision (Fail-Closed)",
                extra={
                    "event": "portal_session_expired",
                    "session_id": str(existing.id),
                    "vendor": existing.vendor,
                    "error_code": "session_expired",
                    "request_id": request_id,
                },
            )
            raise InvalidGrantTargetError(
                "session_expired",
                "Portal session has expired. Please reconnect to start a new session.",
            )

        # Replay or already terminated session: preserve existing terminal status, record audit
        audit_type = (
            AuditEventType.EXPIRED
            if existing.status == SessionStatus.EXPIRED.value
            else AuditEventType.ERROR
        )
        self._db.add(
            AuditEvent(
                session_id=existing.id,
                project_id=existing.project_id,
                site_id=existing.site_id,
                vendor=existing.vendor,
                event_type=audit_type.value,
                ap_mac=existing.ap_mac,
                client_mac_hash=existing.client_mac_hash,
                os_family=existing.os_family,
                metadata_json={
                    "reason": "session_replay",
                    "current_status": existing.status,
                },
                timestamp_utc=now_utc,
            )
        )
        self._db.commit()
        logger.warning(
            "Session token replay blocked (Fail-Closed)",
            extra={
                "event": "portal_session_replay",
                "session_id": str(existing.id),
                "vendor": existing.vendor,
                "error_code": "session_replay",
                "request_id": request_id,
            },
        )
        raise InvalidGrantTargetError(
            "session_replay",
            "Portal session has already been used or closed.",
        )
