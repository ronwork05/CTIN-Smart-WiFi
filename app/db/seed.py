"""Idempotent PoC seed data for proj-demo-a and proj-demo-b (mock adapter only).

NOTE: Real HPE Networking Instant On AP22 deployment_sites are intentionally NOT seeded here
because AP22 SSID, AP identifier, Walled Garden Allowed Domains, and AAA mode are deferred
pending lab verification and PO approval.
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DeploymentSite, Project

DEMO_PROJECTS = [
    {
        "id": uuid.UUID("10000000-0000-4000-8000-000000000001"),
        "code": "proj-demo-a",
        "name": "Dự án Demo A (Mô hình Cửa hàng)",
        "portal_title": "Chào mừng đến Dự án Demo A — Free Guest WiFi",
        "terms_text": (
            "Bằng việc bấm Đồng ý, bạn xác nhận tuân thủ quy định sử dụng WiFi khách "
            "của Dự án Demo A. Kết nối thử nghiệm có thời hạn và không truy cập mạng nội bộ."
        ),
        "brand_color": "#0B5ED7",
        "site": {
            "id": uuid.UUID("20000000-0000-4000-8000-000000000001"),
            "site_code": "site-a-lab-01",
            "site_name": "Điểm lab A — Khu vực Quầy mẫu 01",
            "vendor": "mock",
            "ap_identifier": "mock-ap-01",
            "ssid_name": "CTIN-Demo-A-Mock",
            "allowed_grant_hosts": ["mock-ap.local"],
            "login_ttl_seconds": 300,
        },
    },
    {
        "id": uuid.UUID("10000000-0000-4000-8000-000000000002"),
        "code": "proj-demo-b",
        "name": "Dự án Demo B (Mô hình Sảnh sự kiện)",
        "portal_title": "Chào mừng đến Dự án Demo B — Sự kiện khách mời",
        "terms_text": (
            "Chào mừng khách mời sự kiện Dự án Demo B. Vui lòng đọc và bấm Đồng ý "
            "để tiếp tục truy cập Internet qua cổng WiFi Marketing thử nghiệm."
        ),
        "brand_color": "#198754",
        "site": {
            "id": uuid.UUID("20000000-0000-4000-8000-000000000002"),
            "site_code": "site-b-lab-02",
            "site_name": "Điểm lab B — Khu vực Sảnh mẫu 02",
            "vendor": "mock",
            "ap_identifier": "mock-ap-02",
            "ssid_name": "CTIN-Demo-B-Mock",
            "allowed_grant_hosts": ["mock-ap.local"],
            "login_ttl_seconds": 300,
        },
    },
]


def seed_demo_data(db: Session) -> None:
    """Insert demo projects and mock deployment sites if not already present."""
    for item in DEMO_PROJECTS:
        project = db.scalar(select(Project).where(Project.code == item["code"]))
        if project is None:
            project = Project(
                id=item["id"],
                code=item["code"],
                name=item["name"],
                portal_title=item["portal_title"],
                terms_text=item["terms_text"],
                brand_color=item["brand_color"],
                is_active=True,
            )
            db.add(project)
            db.flush()

        site_cfg = item["site"]
        site = db.scalar(
            select(DeploymentSite).where(DeploymentSite.site_code == site_cfg["site_code"])
        )
        if site is None:
            site = DeploymentSite(
                id=site_cfg["id"],
                project_id=project.id,
                site_code=site_cfg["site_code"],
                site_name=site_cfg["site_name"],
                vendor=site_cfg["vendor"],
                ap_identifier=site_cfg["ap_identifier"],
                ssid_name=site_cfg["ssid_name"],
                allowed_grant_hosts=list(site_cfg["allowed_grant_hosts"]),
                login_ttl_seconds=site_cfg["login_ttl_seconds"],
                is_active=True,
            )
            db.add(site)

    db.commit()
