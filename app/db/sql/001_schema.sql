-- CTIN Smart WiFi V1.0 (PoC) — PostgreSQL 16+ Core Schema
-- Aligned with Planning/02-architecture-and-data-model.md
-- All timestamps are stored in UTC (TIMESTAMPTZ).

SET TIME ZONE 'UTC';

CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY,
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    portal_title VARCHAR(255) NOT NULL,
    terms_text TEXT NOT NULL,
    brand_color VARCHAR(32) NOT NULL DEFAULT '#0B5ED7',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS deployment_sites (
    id UUID PRIMARY KEY,
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    site_code VARCHAR(64) NOT NULL UNIQUE,
    site_name VARCHAR(200) NOT NULL,
    vendor VARCHAR(64) NOT NULL,
    ap_identifier VARCHAR(128) NOT NULL,
    ssid_name VARCHAR(128),
    allowed_grant_hosts JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(allowed_grant_hosts) = 'array'),
    login_ttl_seconds INTEGER NOT NULL DEFAULT 300
        CHECK (login_ttl_seconds > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_deployment_sites_vendor_ap UNIQUE (vendor, ap_identifier)
);

CREATE TABLE IF NOT EXISTS portal_sessions (
    id UUID PRIMARY KEY,
    session_token VARCHAR(128) NOT NULL UNIQUE,
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE RESTRICT,
    site_id UUID NOT NULL REFERENCES deployment_sites(id) ON DELETE RESTRICT,
    vendor VARCHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'INIT'
        CHECK (status IN ('INIT', 'CONSENTED', 'DECLINED', 'GRANT_INITIATED', 'EXPIRED', 'ERROR')),
    client_mac_hash VARCHAR(128),
    ap_mac VARCHAR(128),
    os_family VARCHAR(32) NOT NULL DEFAULT 'Unknown',
    validated_grant_url TEXT NOT NULL,
    -- Non-PII entry metadata only (never stores raw client_mac or secrets)
    entry_metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    expires_at TIMESTAMPTZ NOT NULL,
    decided_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Event model aligned with Planning/02:
-- In PoC, CONSENT serves as the click-consent metric; CLICK is pre-registered
-- in the CHECK constraint so MVP CTR analytics (IMPRESSION -> CLICK -> CONSENT)
-- require no breaking schema migration.
CREATE TABLE IF NOT EXISTS audit_events (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID REFERENCES portal_sessions(id) ON DELETE SET NULL,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    site_id UUID REFERENCES deployment_sites(id) ON DELETE SET NULL,
    vendor VARCHAR(64) NOT NULL,
    event_type VARCHAR(32) NOT NULL
        CHECK (event_type IN ('IMPRESSION', 'CLICK', 'CONSENT', 'DECLINE', 'GRANT_INITIATED', 'EXPIRED', 'ERROR')),
    ap_mac VARCHAR(128),
    client_mac_hash VARCHAR(128),
    os_family VARCHAR(32),
    correlation_key VARCHAR(128),
    metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    timestamp_utc TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_deployment_sites_vendor_ap
    ON deployment_sites (vendor, ap_identifier);

CREATE INDEX IF NOT EXISTS idx_portal_sessions_status_expires
    ON portal_sessions (status, expires_at);

CREATE INDEX IF NOT EXISTS idx_audit_events_session_id
    ON audit_events (session_id);

CREATE INDEX IF NOT EXISTS idx_audit_events_correlation_key
    ON audit_events (correlation_key);

CREATE INDEX IF NOT EXISTS idx_audit_events_timestamp_utc
    ON audit_events (timestamp_utc);

-- Index supporting MVP Venue/Hourly CTR analytics (IMPRESSION / CLICK / CONSENT)
CREATE INDEX IF NOT EXISTS idx_audit_events_analytics_ctr
    ON audit_events (project_id, site_id, event_type, timestamp_utc);
