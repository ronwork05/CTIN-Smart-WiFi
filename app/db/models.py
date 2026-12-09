"""PostgreSQL PoC ORM models: projects, deployment_sites, portal_sessions, audit_events."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntPK, JsonType, UTCDateTime


class SessionStatus(StrEnum):
    """Allowed states for portal_sessions.status."""

    INIT = "INIT"
    CONSENTED = "CONSENTED"
    DECLINED = "DECLINED"
    GRANT_INITIATED = "GRANT_INITIATED"
    EXPIRED = "EXPIRED"
    ERROR = "ERROR"


class AuditEventType(StrEnum):
    """Allowed event types for audit_events.event_type.

    Aligned with Planning/02:
    - In PoC, CONSENT serves as the click-consent metric.
    - CLICK is pre-registered in the CHECK constraint so MVP CTR analytics
      (IMPRESSION -> CLICK -> CONSENT) require no breaking schema migration.
    """

    IMPRESSION = "IMPRESSION"
    CLICK = "CLICK"
    CONSENT = "CONSENT"
    DECLINE = "DECLINE"
    GRANT_INITIATED = "GRANT_INITIATED"
    EXPIRED = "EXPIRED"
    ERROR = "ERROR"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    """Multi-tenant WiFi Marketing project configuration."""

    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    portal_title: Mapped[str] = mapped_column(String(255), nullable=False)
    terms_text: Mapped[str] = mapped_column(Text, nullable=False)
    brand_color: Mapped[str] = mapped_column(String(32), nullable=False, default="#0B5ED7")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=_utc_now)

    sites: Mapped[list[DeploymentSite]] = relationship(back_populates="project")


class DeploymentSite(Base):
    """Server-side mapping from (vendor, ap_identifier) to project/site and grant whitelist."""

    __tablename__ = "deployment_sites"
    __table_args__ = (
        UniqueConstraint("vendor", "ap_identifier", name="uq_deployment_sites_vendor_ap"),
        CheckConstraint("login_ttl_seconds > 0", name="ck_deployment_sites_positive_ttl"),
        Index("idx_deployment_sites_vendor_ap", "vendor", "ap_identifier"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    site_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    site_name: Mapped[str] = mapped_column(String(200), nullable=False)
    vendor: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    ap_identifier: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    ssid_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    allowed_grant_hosts: Mapped[list[str]] = mapped_column(JsonType, nullable=False, default=list)
    login_ttl_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=300)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=_utc_now)

    project: Mapped[Project] = relationship(back_populates="sites")


class PortalSession(Base):
    """One-time captive portal login session with atomic state transitions."""

    __tablename__ = "portal_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('INIT', 'CONSENTED', 'DECLINED', 'GRANT_INITIATED', 'EXPIRED', 'ERROR')",
            name="ck_portal_sessions_status",
        ),
        Index("idx_portal_sessions_status_expires", "status", "expires_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    session_token: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("projects.id", ondelete="RESTRICT"), nullable=False
    )
    site_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("deployment_sites.id", ondelete="RESTRICT"), nullable=False
    )
    vendor: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=SessionStatus.INIT.value)
    client_mac_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ap_mac: Mapped[str | None] = mapped_column(String(128), nullable=True)
    os_family: Mapped[str] = mapped_column(String(32), nullable=False, default="Unknown")
    validated_grant_url: Mapped[str] = mapped_column(Text, nullable=False)
    # Non-PII entry metadata only (never stores raw client_mac or secrets)
    entry_metadata_json: Mapped[dict[str, Any]] = mapped_column(
        JsonType, nullable=False, default=dict
    )
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    decided_at: Mapped[datetime | None] = mapped_column(UTCDateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=_utc_now)


class AuditEvent(Base):
    """Immutable UTC audit trail for PoC log reconciliation and MVP CTR analytics."""

    __tablename__ = "audit_events"
    __table_args__ = (
        CheckConstraint(
            "event_type IN ('IMPRESSION', 'CLICK', 'CONSENT', 'DECLINE', 'GRANT_INITIATED', 'EXPIRED', 'ERROR')",
            name="ck_audit_events_event_type",
        ),
        Index("idx_audit_events_session_id", "session_id"),
        Index("idx_audit_events_correlation_key", "correlation_key"),
        Index("idx_audit_events_timestamp_utc", "timestamp_utc"),
        Index("idx_audit_events_analytics_ctr", "project_id", "site_id", "event_type", "timestamp_utc"),
    )

    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("portal_sessions.id", ondelete="SET NULL"), nullable=True
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    site_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("deployment_sites.id", ondelete="SET NULL"), nullable=True
    )
    vendor: Mapped[str] = mapped_column(String(64), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    ap_mac: Mapped[str | None] = mapped_column(String(128), nullable=True)
    client_mac_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    os_family: Mapped[str | None] = mapped_column(String(32), nullable=True)
    correlation_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JsonType, nullable=False, default=dict)
    timestamp_utc: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=_utc_now)
