-- CTIN Smart WiFi V1.0 (PoC) — FreeRADIUS Accounting & Post-Auth Schema (PostgreSQL 16+)
-- Supports RFC 2866 Accounting (Start / Interim-Update / Stop) and UTC +/-5s reconciliation (TC-D02).
-- Never stores raw RADIUS passwords (radpostauth.pass always persists '[REDACTED]').

SET TIME ZONE 'UTC';

CREATE TABLE IF NOT EXISTS radacct (
    radacctid BIGSERIAL PRIMARY KEY,
    acctsessionid VARCHAR(64) NOT NULL,
    acctuniqueid VARCHAR(64) NOT NULL UNIQUE,
    username VARCHAR(128) NOT NULL DEFAULT '',
    nasipaddress INET NOT NULL,
    nasportid VARCHAR(64),
    nasporttype VARCHAR(32),
    acctstarttime TIMESTAMPTZ,
    acctupdatetime TIMESTAMPTZ,
    acctstoptime TIMESTAMPTZ,
    acctinterval BIGINT,
    acctsessiontime BIGINT,
    acctauthentic VARCHAR(32),
    acctinputoctets BIGINT,
    acctoutputoctets BIGINT,
    calledstationid VARCHAR(64),
    callingstationid VARCHAR(64),
    acctterminatecause VARCHAR(64),
    framedipaddress INET,
    class TEXT
);

CREATE INDEX IF NOT EXISTS idx_radacct_username
    ON radacct (username);

CREATE INDEX IF NOT EXISTS idx_radacct_acctsessionid
    ON radacct (acctsessionid);

CREATE INDEX IF NOT EXISTS idx_radacct_acctstarttime
    ON radacct (acctstarttime);

CREATE INDEX IF NOT EXISTS idx_radacct_acctstoptime
    ON radacct (acctstoptime);

CREATE TABLE IF NOT EXISTS radpostauth (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(128) NOT NULL,
    pass VARCHAR(64) NOT NULL DEFAULT '[REDACTED]',
    reply VARCHAR(32) NOT NULL,
    calledstationid VARCHAR(64),
    callingstationid VARCHAR(64),
    authdate TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_radpostauth_username
    ON radpostauth (username);

CREATE INDEX IF NOT EXISTS idx_radpostauth_authdate
    ON radpostauth (authdate);
