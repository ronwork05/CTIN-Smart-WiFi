-- CTIN Smart WiFi V1.0 (PoC) — Lab-Verified HPE Instant On AP22 Deployment Sites (Branch A)
-- Zero secrets, zero PII, zero raw MAC addresses.
-- Resolves multi-tenant context server-side by (vendor, ap_identifier = "<site>::<network>").

SET TIME ZONE 'UTC';

INSERT INTO deployment_sites (
    id,
    project_id,
    site_code,
    site_name,
    vendor,
    ap_identifier,
    ssid_name,
    allowed_grant_hosts,
    login_ttl_seconds,
    is_active
)
SELECT
    '30000000-0000-4000-8000-000000000001'::uuid,
    p.id,
    'site-a-ap22-lab',
    'Điểm lab AP22 A — CTIN-Lab-DemoA',
    'hpe_instant_on',
    'CTIN-SmartWiFi-Lab::CTIN-Lab-DemoA',
    'CTIN-Lab-DemoA',
    '["captive-2022.aio.cloudauth.net"]'::jsonb,
    300,
    TRUE
FROM projects AS p
WHERE p.code = 'proj-demo-a'
ON CONFLICT (site_code) DO NOTHING;

INSERT INTO deployment_sites (
    id,
    project_id,
    site_code,
    site_name,
    vendor,
    ap_identifier,
    ssid_name,
    allowed_grant_hosts,
    login_ttl_seconds,
    is_active
)
SELECT
    '30000000-0000-4000-8000-000000000002'::uuid,
    p.id,
    'site-b-ap22-lab',
    'Điểm lab AP22 B — CTIN-Lab-DemoB',
    'hpe_instant_on',
    'CTIN-SmartWiFi-Lab::CTIN-Lab-DemoB',
    'CTIN-Lab-DemoB',
    '["captive-2022.aio.cloudauth.net"]'::jsonb,
    300,
    TRUE
FROM projects AS p
WHERE p.code = 'proj-demo-b'
ON CONFLICT (site_code) DO NOTHING;

INSERT INTO deployment_sites (
    id,
    project_id,
    site_code,
    site_name,
    vendor,
    ap_identifier,
    ssid_name,
    allowed_grant_hosts,
    login_ttl_seconds,
    is_active
)
SELECT
    '30000000-0000-4000-8000-000000000003'::uuid,
    p.id,
    'site-guest-lab-ap22',
    'Điểm lab AP22 — Guest-Lab (Smoke Test)',
    'hpe_instant_on',
    'CTIN-SmartWiFi-Lab::Guest-Lab',
    'Guest-Lab',
    '["captive-2022.aio.cloudauth.net"]'::jsonb,
    300,
    TRUE
FROM projects AS p
WHERE p.code = 'proj-demo-a'
ON CONFLICT (site_code) DO NOTHING;
