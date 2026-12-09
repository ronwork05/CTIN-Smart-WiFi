"""Vendor-agnostic PostgreSQL/SQLAlchemy repository for Captive Portal state & audit trail."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.models import (
    AuditEvent,
    AuditEventType,
    DeploymentSite,
    PortalSession,
    Project,
    SessionStatus,
)
from app.db.state_machine import (
    assert_valid_transition,
    build_atomic_init_transition_stmt,
)


class TransitionOutcome(StrEnum):
    """Outcome of an atomic INIT -> CONSENTED / DECLINED transition attempt."""

    SUCCEEDED = "SUCCEEDED"
    EXPIRED = "EXPIRED"
    REPLAY = "REPLAY"
    NOT_FOUND = "NOT_FOUND"


@dataclass(frozen=True)
class AtomicTransitionResult:
    """Result returned by PortalRepository.transition_init_atomic()."""

    outcome: TransitionOutcome
    session: PortalSession | None = None
    current_status: str | None = None


class PortalRepository:
    """Encapsulates all tenant resolution, atomic state transitions, and audit persistence.

    Contains ZERO vendor-specific branching (`if vendor == ...`).
    """

    def __init__(self, db: Session) -> None:
        self._db = db

    def _is_postgres(self) -> bool:
        bind = self._db.get_bind()
        return bind is not None and bind.dialect.name == "postgresql"

    def resolve_active_site(
        self,
        vendor: str,
        ap_identifier: str,
    ) -> tuple[DeploymentSite, Project] | None:
        """Resolve active (deployment_site, project) server-side by (vendor, ap_identifier)."""
        row = self._db.execute(
            select(DeploymentSite, Project)
            .join(Project, DeploymentSite.project_id == Project.id)
            .where(
                DeploymentSite.vendor == vendor,
                DeploymentSite.ap_identifier == ap_identifier,
                DeploymentSite.is_active.is_(True),
                Project.is_active.is_(True),
            )
        ).first()
        if row is None:
            return None
        return row[0], row[1]

    def get_tenant_context(
        self,
        project_id: uuid.UUID,
        site_id: uuid.UUID,
    ) -> tuple[Project, DeploymentSite] | None:
        """Load Project and DeploymentSite associated with an existing PortalSession."""
        project = self._db.get(Project, project_id)
        site = self._db.get(DeploymentSite, site_id)
        if project is None or site is None:
            return None
        return project, site

    def create_session_with_impression(
        self,
        *,
        session_token: str,
        project_id: uuid.UUID,
        site_id: uuid.UUID,
        vendor: str,
        client_mac_hash: str | None,
        ap_mac: str | None,
        os_family: str,
        validated_grant_url: str,
        entry_metadata_json: dict[str, Any],
        expires_at: datetime,
        reconciliation_keys: dict[str, str],
        now_utc: datetime | None = None,
    ) -> PortalSession:
        """Persist a new INIT PortalSession together with its IMPRESSION AuditEvent."""
        created_at = now_utc or datetime.now(timezone.utc)
        portal_session = PortalSession(
            session_token=session_token,
            project_id=project_id,
            site_id=site_id,
            vendor=vendor,
            status=SessionStatus.INIT.value,
            client_mac_hash=client_mac_hash,
            ap_mac=ap_mac,
            os_family=os_family,
            validated_grant_url=validated_grant_url,
            entry_metadata_json=entry_metadata_json,
            expires_at=expires_at,
            created_at=created_at,
        )
        self._db.add(portal_session)
        self._db.flush()

        self._db.add(
            AuditEvent(
                session_id=portal_session.id,
                project_id=project_id,
                site_id=site_id,
                vendor=vendor,
                event_type=AuditEventType.IMPRESSION.value,
                ap_mac=ap_mac,
                client_mac_hash=client_mac_hash,
                os_family=os_family,
                correlation_key=reconciliation_keys.get("correlation_key"),
                metadata_json={"reconciliation_keys": reconciliation_keys},
                timestamp_utc=created_at,
            )
        )
        self._db.commit()
        return portal_session

    def transition_init_atomic(
        self,
        *,
        session_token: str,
        target_status: SessionStatus,
        now_utc: datetime | None = None,
    ) -> AtomicTransitionResult:
        """Atomically transition a session from INIT -> CONSENTED or DECLINED.

        Guarantees anti-replay and race-condition safety via:
          UPDATE portal_sessions ... WHERE session_token = :tok AND status = 'INIT' AND expires_at > NOW()
        """
        effective_now = now_utc or datetime.now(timezone.utc)
        stmt = build_atomic_init_transition_stmt(
            session_token=session_token,
            target_status=target_status,
            now_utc=effective_now,
            is_postgres=self._is_postgres(),
        )
        result = self._db.execute(stmt)
        self._db.commit()

        if result.rowcount == 1:
            session = self._db.scalar(
                select(PortalSession).where(PortalSession.session_token == session_token)
            )
            return AtomicTransitionResult(
                outcome=TransitionOutcome.SUCCEEDED,
                session=session,
                current_status=target_status.value,
            )

        existing = self._db.scalar(
            select(PortalSession).where(PortalSession.session_token == session_token)
        )
        if existing is None:
            return AtomicTransitionResult(outcome=TransitionOutcome.NOT_FOUND)

        if existing.status == SessionStatus.INIT.value and existing.expires_at <= effective_now:
            assert_valid_transition(SessionStatus.INIT, SessionStatus.EXPIRED)
            exp_res = self._db.execute(
                update(PortalSession)
                .where(
                    PortalSession.id == existing.id,
                    PortalSession.status == SessionStatus.INIT.value,
                )
                .values(status=SessionStatus.EXPIRED.value, decided_at=effective_now)
            )
            if exp_res.rowcount == 1:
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
                        timestamp_utc=effective_now,
                    )
                )
                self._db.commit()
                return AtomicTransitionResult(
                    outcome=TransitionOutcome.EXPIRED,
                    session=existing,
                    current_status=SessionStatus.EXPIRED.value,
                )
            self._db.commit()
            refreshed = self._db.get(PortalSession, existing.id)
            current = refreshed.status if refreshed else existing.status
            return AtomicTransitionResult(
                outcome=TransitionOutcome.REPLAY,
                session=refreshed or existing,
                current_status=current,
            )

        # Session already used/closed: preserve terminal state and log replay audit event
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
                timestamp_utc=effective_now,
            )
        )
        self._db.commit()
        return AtomicTransitionResult(
            outcome=TransitionOutcome.REPLAY,
            session=existing,
            current_status=existing.status,
        )

    def transition_consented_to_grant_initiated(
        self,
        *,
        portal_session: PortalSession,
        correlation_key: str | None,
        metadata_json: dict[str, Any],
        now_utc: datetime | None = None,
    ) -> bool:
        """Transition CONSENTED -> GRANT_INITIATED and persist GRANT_INITIATED audit event."""
        assert_valid_transition(SessionStatus.CONSENTED, SessionStatus.GRANT_INITIATED)
        ts = now_utc or datetime.now(timezone.utc)
        res = self._db.execute(
            update(PortalSession)
            .where(
                PortalSession.id == portal_session.id,
                PortalSession.status == SessionStatus.CONSENTED.value,
            )
            .values(status=SessionStatus.GRANT_INITIATED.value)
        )
        if res.rowcount != 1:
            self._db.rollback()
            return False

        self._db.add(
            AuditEvent(
                session_id=portal_session.id,
                project_id=portal_session.project_id,
                site_id=portal_session.site_id,
                vendor=portal_session.vendor,
                event_type=AuditEventType.GRANT_INITIATED.value,
                ap_mac=portal_session.ap_mac,
                client_mac_hash=portal_session.client_mac_hash,
                os_family=portal_session.os_family,
                correlation_key=correlation_key or None,
                metadata_json=metadata_json,
                timestamp_utc=ts,
            )
        )
        self._db.commit()
        return True

    def mark_session_error(
        self,
        *,
        portal_session: PortalSession,
        error_code: str,
        metadata_json: dict[str, Any] | None = None,
        now_utc: datetime | None = None,
    ) -> None:
        """Move an active session to ERROR and record an ERROR audit event."""
        self._db.rollback()
        ts = now_utc or datetime.now(timezone.utc)
        payload = {"error_code": error_code}
        if metadata_json:
            payload.update(metadata_json)
        try:
            self._db.execute(
                update(PortalSession)
                .where(PortalSession.id == portal_session.id)
                .values(status=SessionStatus.ERROR.value)
            )
            self._db.add(
                AuditEvent(
                    session_id=portal_session.id,
                    project_id=portal_session.project_id,
                    site_id=portal_session.site_id,
                    vendor=portal_session.vendor,
                    event_type=AuditEventType.ERROR.value,
                    ap_mac=portal_session.ap_mac,
                    client_mac_hash=portal_session.client_mac_hash,
                    os_family=portal_session.os_family,
                    metadata_json=payload,
                    timestamp_utc=ts,
                )
            )
            self._db.commit()
        except SQLAlchemyError:
            self._db.rollback()

    def record_audit_event(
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
        now_utc: datetime | None = None,
    ) -> AuditEvent:
        """Append an immutable AuditEvent and commit."""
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
            timestamp_utc=now_utc or datetime.now(timezone.utc),
        )
        self._db.add(event)
        self._db.commit()
        return event

    def record_audit_best_effort(self, **kwargs: Any) -> None:
        """Append an AuditEvent without raising if the database is unavailable."""
        try:
            self.record_audit_event(**kwargs)
        except SQLAlchemyError:
            self._db.rollback()
