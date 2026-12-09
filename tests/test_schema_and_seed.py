"""Tests for PostgreSQL DDL, SQL seed, ORM CheckConstraints, and idempotent demo seed."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.models import AuditEvent, DeploymentSite, PortalSession, Project
from app.db.seed import seed_demo_data

SQL_DIR = Path(__file__).resolve().parent.parent / "app" / "db" / "sql"


def test_postgresql_ddl_defines_4_core_tables_and_constraints() -> None:
    ddl = (SQL_DIR / "001_schema.sql").read_text(encoding="utf-8")

    for table_name in ("projects", "deployment_sites", "portal_sessions", "audit_events"):
        assert f"CREATE TABLE IF NOT EXISTS {table_name}" in ddl

    assert "TIMESTAMPTZ" in ddl
    assert "JSONB" in ddl
    assert "allowed_grant_hosts JSONB" in ddl
    assert "login_ttl_seconds INTEGER" in ddl
    assert "session_token VARCHAR(128) NOT NULL UNIQUE" in ddl
    assert "correlation_key VARCHAR(128)" in ddl
    assert "timestamp_utc TIMESTAMPTZ" in ddl
    assert "'INIT', 'CONSENTED', 'DECLINED', 'GRANT_INITIATED', 'EXPIRED', 'ERROR'" in ddl
    assert (
        "'IMPRESSION', 'CLICK', 'CONSENT', 'DECLINE', 'GRANT_INITIATED', 'EXPIRED', 'ERROR'"
        in ddl
    )
    assert "idx_audit_events_analytics_ctr" in ddl


def test_sql_seed_defines_demo_projects_cleanly_without_ap22_assumptions() -> None:
    seed_sql = (SQL_DIR / "002_seed_demo.sql").read_text(encoding="utf-8")
    assert "proj-demo-a" in seed_sql
    assert "site-a-lab-01" in seed_sql
    assert "proj-demo-b" in seed_sql
    assert "site-b-lab-02" in seed_sql
    assert "ON CONFLICT (code) DO NOTHING" in seed_sql
    assert "ON CONFLICT (site_code) DO NOTHING" in seed_sql
    assert "hpe_instant_on" not in seed_sql


def test_orm_seed_is_idempotent_and_contains_both_demo_tenants(db_session) -> None:
    seed_demo_data(db_session)  # second run must be a no-op

    projects = list(db_session.scalars(select(Project).order_by(Project.code.asc())))
    assert [p.code for p in projects] == ["proj-demo-a", "proj-demo-b"]

    sites = list(
        db_session.scalars(select(DeploymentSite).order_by(DeploymentSite.site_code.asc()))
    )
    assert [s.site_code for s in sites] == ["site-a-lab-01", "site-b-lab-02"]
    assert all(s.vendor == "mock" for s in sites)
    assert all(s.allowed_grant_hosts == ["mock-ap.local"] for s in sites)


def test_db_check_constraints_reject_invalid_status_event_and_ttl(db_session) -> None:
    project = db_session.scalar(select(Project).where(Project.code == "proj-demo-a"))
    site = db_session.scalar(select(DeploymentSite).where(DeploymentSite.site_code == "site-a-lab-01"))
    assert project is not None and site is not None

    bad_site = DeploymentSite(
        project_id=project.id,
        site_code="site-bad-ttl",
        site_name="Bad TTL",
        vendor="mock",
        ap_identifier="bad-ap-01",
        allowed_grant_hosts=["mock-ap.local"],
        login_ttl_seconds=0,
    )
    db_session.add(bad_site)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    bad_session = PortalSession(
        session_token="bad-status-token",
        project_id=project.id,
        site_id=site.id,
        vendor="mock",
        status="INVALID_STATE",
        validated_grant_url="https://mock-ap.local/grant",
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
    )
    db_session.add(bad_session)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    bad_event = AuditEvent(
        vendor="mock",
        event_type="INVALID_EVENT",
    )
    db_session.add(bad_event)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
