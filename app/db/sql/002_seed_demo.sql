-- CTIN Smart WiFi V1.0 (PoC) — Clean Idempotent Demo Seed Data (dev/test mock only)
-- Zero secrets, zero PII, zero real MAC addresses.
-- NOTE: Real HPE Networking Instant On AP22 sites are intentionally NOT seeded here
-- because AP22 hardware/firmware, Guest SSID/VLAN, Walled Garden, and AAA mode
-- are deferred pending lab verification and PO approval.

SET TIME ZONE 'UTC';

INSERT INTO projects (id, code, name, portal_title, terms_text, brand_color, is_active)
VALUES
    (
        '10000000-0000-4000-8000-000000000001'::uuid,
        'proj-demo-a',
        'Dự án Demo A (Mô hình Cửa hàng)',
        'Chào mừng đến Dự án Demo A — Free Guest WiFi',
        'Bằng việc bấm Đồng ý, bạn xác nhận tuân thủ quy định sử dụng WiFi khách của Dự án Demo A. Kết nối thử nghiệm có thời hạn và không truy cập mạng nội bộ.',
        '#0B5ED7',
        TRUE
    ),
    (
        '10000000-0000-4000-8000-000000000002'::uuid,
        'proj-demo-b',
        'Dự án Demo B (Mô hình Sảnh sự kiện)',
        'Chào mừng đến Dự án Demo B — Sự kiện khách mời',
        'Chào mừng khách mời sự kiện Dự án Demo B. Vui lòng đọc và bấm Đồng ý để tiếp tục truy cập Internet qua cổng WiFi Marketing thử nghiệm.',
        '#198754',
        TRUE
    )
ON CONFLICT (code) DO NOTHING;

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
    '20000000-0000-4000-8000-000000000001'::uuid,
    p.id,
    'site-a-lab-01',
    'Điểm lab A — Khu vực Quầy mẫu 01',
    'mock',
    'mock-ap-01',
    'CTIN-Demo-A-Mock',
    '["mock-ap.local"]'::jsonb,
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
    '20000000-0000-4000-8000-000000000002'::uuid,
    p.id,
    'site-b-lab-02',
    'Điểm lab B — Khu vực Sảnh mẫu 02',
    'mock',
    'mock-ap-02',
    'CTIN-Demo-B-Mock',
    '["mock-ap.local"]'::jsonb,
    300,
    TRUE
FROM projects AS p
WHERE p.code = 'proj-demo-b'
ON CONFLICT (site_code) DO NOTHING;
