# CTIN-Smart-WiFi

**CTIN Smart WiFi V1.0 (PoC)** — Giải pháp WiFi Marketing cho thuê theo dự án.

> **Trạng thái hiện tại (cập nhật 09/12/2026):** **Planning (`Đã gửi bộ rà soát trước Review #1 cho PO — chưa ký duyệt xong / chờ PO Approval`)**. Bộ tài liệu rà soát (`README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md`, `CTIN/Reports/Report_09.12.26.S.md` bổ sung cho bản sáng `Report_09.12.26.md`, và Phiếu chốt quyết định PO Mục 2.2 cho `A-01`, `A-03`, `A-04`) đã trình PO trước phiên họp Review #1. Nhánh `main` (`5a51a47`, gồm 8 file theo dõi `.gitignore`, `README.md`, `Planning/README.md`, `Planning/01..05`) giữ nguyên bộ đặc tả chưa hợp nhất mã nguồn ứng dụng, **chưa kích hoạt Entry Gate và chưa gắn tag `v0.1.0-poc`**. Hạ tầng Ubuntu Lab VM (`ubuntu-docker-lab`) đã hoàn tất điều kiện tiên quyết W1 (Python `3.14.4` + `~/.venv`, `pytest 9.2.0`, Docker Engine `29.10.1` non-root, Docker Compose `v5.8.1`, Git `2.53.0`, `Etc/UTC` + NTP active). Đồng thời, 2 nhánh chuẩn bị kỹ thuật độc lập (`feat/poc-scaffold` tại `ac6dffd` với `33/33` `pytest` passed; `feat/db-schema-and-adapter-contract` tại `cc69917` với `22/22` `pytest` passed) đã được tích hợp sạch lên nhánh riêng **`integration/poc-core`** (đồng bộ `app/routers/portal.py`, validator Fail-Closed cho `MAC_HASH_SECRET`, đồng hồ DB cho hết hạn TTL, `Cache-Control: no-store`, structured UTC JSON log kèm `client_mac_hash`/`ap_mac`, mount `:ro` `001_schema.sql`/`002_seed_demo.sql` và healthcheck `/healthz` trong Docker Compose), đạt **`106/106` `pytest` passed** trên SQLite cục bộ — đang **chờ Review #1 / PO phê duyệt** trước khi hợp nhất lên `main` hoặc gắn `v0.1.0-poc`.

---

## 1. Mục tiêu & Phần cứng mục tiêu PoC

- **Phần cứng thật & Nền tảng quản trị mục tiêu:** **HPE Networking Instant On Access Point AP22** (`vendor_code`: `hpe_instant_on`), quản lý tập trung qua **HPE Instant On Cloud Portal**.
  - Yêu cầu Gate nghiệm thu phần cứng: Đạt **`3/3` hệ điều hành (`iOS`, `Android`, `Windows`)** trên **Instant On AP22 thật**, hoàn tất kịch bản đa dự án, Fail-Closed, cô lập mạng nội bộ và đối chiếu log.
- **Adapter phát triển/kiểm thử nội bộ:** **`mock`** — chỉ phục vụ phát triển giao diện, kiểm thử hồi quy state machine và kiểm tra bảo mật bằng `pytest` ở local/CI; **không tính** vào Gate nghiệm thu phần cứng.

---

## 2. Kiến trúc & Nguyên tắc bảo mật cốt lõi

- **Topology & Stack dự kiến (Linux VM):**
  - **Nginx (`HTTPS 443`):** Reverse proxy kết thúc TLS (`TLS 1.2/1.3`), chuyển tiếp `X-Forwarded-For` và `X-Request-ID`, đặt `proxy_redirect off` và `proxy_intercept_errors on` (trả `503` Fail-Closed).
  - **FastAPI Portal:** Tầng điều khiển lõi tích hợp qua giao diện `VendorAdapter` 6 phương thức chuẩn (`capabilities()`, `parse_entry_request()`, `validate_grant_target()`, `build_grant_action()`, `build_decline_action()`, `extract_reconciliation_keys()`) — **tuyệt đối không có `if vendor == ...` trong FastAPI**.
  - **PostgreSQL (`postgres:16-alpine` trên `internal_db_net` với `internal: true`):** Cô lập hoàn toàn trên mạng nội bộ Docker (tách biệt với `edge_net`), không publish port ra ngoài host VM; lưu 4 bảng cốt lõi (`projects`, `deployment_sites`, `portal_sessions`, `audit_events`).
  - **FreeRADIUS (tùy chọn `--profile radius`):** Lắng nghe `UDP 1812` (Auth, `RFC 2865`) và `UDP 1813` (Accounting `Start`/`Interim-Update`/`Stop`, `RFC 2866`), tách biệt hoàn toàn khỏi Guest VLAN và chỉ mở cho mạng quản trị AP22/lab khi cấu hình RADIUS được xác minh & PO duyệt.
- **Multi-tenant phía máy chủ:** Resolve `(project_id, site_id)` từ bảng `deployment_sites` cho 2 cấu hình dự án mẫu giả lập (`proj-demo-a` / `site-a-lab-01`, `proj-demo-b` / `site-b-lab-02`); không tin tham số định danh do trình duyệt gửi.
- **Chống Open Redirect:** Đích cấp quyền bắt buộc dùng scheme `https` và thuộc danh sách trắng `allowed_grant_hosts` của từng site (kiểm tra ở cả Adapter và Defense-in-depth trong `PortalService`).
- **State Machine, Chống Replay nguyên tử & Event Model:** Vòng đời `portal_sessions.status` (`INIT`, `CONSENTED`, `DECLINED`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`) với `session_token` dùng một lần được cập nhật nguyên tử trong PostgreSQL bằng `UPDATE ... WHERE status = 'INIT' AND expires_at > NOW()`; bảng `audit_events.event_type` chuẩn hóa (`IMPRESSION`, `CLICK` lót đường MVP CTR, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`).
- **Fail-Closed & Cô lập mạng:** Từ chối, hết hạn, tham số sai, vi phạm whitelist hoặc sự cố Portal/DB/AAA đều trả lỗi an toàn (`400`/`403`/`503`), **không redirect cấp quyền** và giữ chặn Internet (yêu cầu tắt Fail-Open/Bypass trên AP22). Guest VLAN bị cô lập hoàn toàn khỏi mạng nội bộ CTIN.
- **Đối chiếu log:** Đồng bộ thời gian hệ thống chuẩn **UTC (`±5s`)**; khớp `session_id`, `client_mac_hash`/`client_mac`, `ap_mac`, `timestamp_utc` và `Acct-Session-Id` (nếu bật RADIUS Accounting).

---

## 3. Tài liệu quy hoạch (`Planning/`)

| Tài liệu | Nội dung |
| :--- | :--- |
| [Planning/README.md](./Planning/README.md) | Tổng quan bộ đặc tả, tài liệu tham chiếu & nguyên tắc cập nhật |
| [01-poc-roadmap-and-raci.md](./Planning/01-poc-roadmap-and-raci.md) | Entry Gate (AP22 thật), phạm vi In/Out-of-scope, lộ trình 4 chặng (Tuần 1–8), RACI & tiêu chí bàn giao |
| [02-architecture-and-data-model.md](./Planning/02-architecture-and-data-model.md) | Kiến trúc Control/Data Plane, sequence diagram Fail-Closed, Schema PostgreSQL & Threat Model |
| [03-adapter-contract.md](./Planning/03-adapter-contract.md) | Hợp đồng `VendorAdapter`, đặc tả `hpe_instant_on` (AP22) & `mock` (dev-only), Ma trận hỗ trợ |
| [04-test-matrix-and-acceptance.md](./Planning/04-test-matrix-and-acceptance.md) | Lab Inventory AP22, Test Matrix `TC-A..E`, đối chiếu log `UTC ±5s`, redaction & checklist PO |
| [05-assumptions-and-open-questions.md](./Planning/05-assumptions-and-open-questions.md) | Các hạng mục chờ xác minh thực tế trên lab AP22 & PO duyệt, câu hỏi MVP & Risk Register |

> **Tài liệu đồng hành trên Google Drive (`CTIN/`):**
> - `README/PROJECT_CONTEXT.md` *(tài liệu ngữ cảnh sống của dự án)* & `Hướng Dẫn Thiết Lập Môi Trường & Làm Việc Với CTIN-Smart-WiFi.md`
> - `Docs for Research/CTIN_SmartWiFi_Network_Fundamentals_and_AP22_Flow.md` + chuẩn tham chiếu `RFC 2865`, `RFC 2866`, `RFC 8908`, `RFC 8910`
> - `README/WMP_SRS_v1.0/` *(16 file `.xlsx`: `20261208-SL_SRS-WMP-v1.0.xlsx` + 15 `FL_SRS`, v1.0 `08/12/2026`, `Draft for review`, chỉ đọc — baseline định hướng Platform/MVP)* & `README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md` *(bản chỉ mục & đối chiếu PoC vs. MVP)*
> - `Reports/CTIN_AP22_4_Component_Flow.png` *(sơ đồ 4 thành phần / 4 chặng / 13 bước)*, `Reports/Report_08.12.26.md` *(mốc chuẩn hóa AP22 ngày 08/12)* & `Reports/Report_09.12.26.S.md` *(báo cáo bổ sung ngày 09/12/2026 — kế thừa `Report_09.12.26.md`, rà soát repo, chỉ mục `WMP_SRS_v1.0`, nhánh `integration/poc-core` & trạng thái Review #1)*

---

## 4. Trạng thái nhánh chuẩn bị kỹ thuật & Lộ trình hợp nhất sau Review #1

Tính đến ngày **09/12/2026** (chi tiết tại `CTIN/Reports/Report_09.12.26.S.md`), repository đang duy trì kỷ luật tách bạch giữa nhánh `main` (chỉ chứa tài liệu đặc tả) với nhánh tích hợp sạch `integration/poc-core` và 2 nhánh chuẩn bị lịch sử chưa merge lên `main`:

| Nhánh | Commit | Phạm vi hiện có | Kết quả kiểm chứng cục bộ | Trạng thái quản trị |
| :--- | :---: | :--- | :--- | :--- |
| `main` | `5a51a47` | `.gitignore`, `README.md`, `Planning/01..05` (`8` file theo dõi; chưa có code ứng dụng) | Đã đồng bộ đặc tả AP22, đối chiếu `WMP_SRS_v1.0` & W1 Lab VM | **Draft — Chờ Review #1 / PO Approval** (chưa gắn `v0.1.0-poc`) |
| `integration/poc-core` | *HEAD nhánh tích hợp* | Hợp nhất sạch 2 nhánh chuẩn bị (`app/`, `tests/`, `nginx/`, `docker-compose.yml`), đồng bộ `portal.py`, validator Fail-Closed `MAC_HASH_SECRET`, đồng hồ DB cho TTL expiry, `Cache-Control: no-store`, JSON log UTC kèm `client_mac_hash`/`ap_mac`, mount `:ro` `001_schema.sql`/`002_seed_demo.sql` & healthcheck `/healthz` | `pytest -v`: **106/106 passed** *(SQLite cục bộ + biên dịch SQL PostgreSQL)* | **Chờ Review #1 / PO Approval** trước khi hợp nhất lên `main` & chạy E2E trên `ubuntu-docker-lab` |
| `feat/poc-scaffold` *(nhánh chuẩn bị lịch sử)* | `ac6dffd` | Khung FastAPI (`app/main.py`, `routers/`, `templates/`), `VendorAdapter`, `Dockerfile`, `docker-compose.yml`, `nginx/` TLS, `tests/` (`41` file) | `pytest -v`: **33/33 passed** *(SQLite cục bộ)* | Đã gộp vào `integration/poc-core` |
| `feat/db-schema-and-adapter-contract` *(nhánh chuẩn bị lịch sử)* | `cc69917` | DDL PostgreSQL 16+ (`001_schema.sql`), seed cố định (`002_seed_demo.sql`), `PortalRepository`, `state_machine.py`, ORM đồng bộ (`CLICK`, `CHECK`, index CTR), `VendorAdapter` & AST/extensibility tests (`25` file) | `pytest -v`: **22/22 passed** *(SQLite + biên dịch SQL PostgreSQL)* | Đã gộp vào `integration/poc-core` |

### Lộ trình hợp nhất & kiểm chứng sau khi PO phê duyệt (`Review #1 Passed`)

1. **Hợp nhất sạch lên `main` (`integration/poc-core` -> `main`):** Bước gộp 2 nhánh chuẩn bị, đồng bộ `app/routers/portal.py` và gia cố validator Fail-Closed `MAC_HASH_SECRET` đã hoàn tất và pass `106/106` `pytest` trên `integration/poc-core`. Sau khi PO ký duyệt Review #1, tiến hành hợp nhất nhánh tích hợp này vào `main`.
2. **Đồng nhất môi trường & kiểm chứng E2E trên `ubuntu-docker-lab` (`TC-E01`, `TC-E02`):** Lưu ý `Dockerfile` sử dụng `python:3.12-slim` trong khi host `ubuntu-docker-lab` đang dùng Python `3.14.4` — mọi kiểm thử tái lập chạy qua Docker Compose để bảo đảm runtime đồng nhất, đồng thời thực thi kiểm thử E2E trên container **PostgreSQL 16 (tự chạy `001_schema.sql` & `002_seed_demo.sql`) + Nginx TLS 443 + FastAPI** với `APP_ENV=lab` và `MAC_HASH_SECRET` hợp lệ.
3. **Tích hợp phần cứng thật (`hpe_instant_on`):** Chỉ triển khai `HpeInstantOnAdapter` (và `--profile radius` nếu chọn Nhánh A) sau khi thu thập đầy đủ thông số `lab-verified` trên **HPE Networking Instant On AP22** cùng Network (Anh Nam) và được PO phê duyệt.

Cấu trúc dự kiến sau khi hợp nhất lên `main` gồm:

- `app/` — FastAPI core (`routers/`, `services/`, `logging_config.py`), PostgreSQL DDL/repository/state machine (`db/`), `VendorAdapter` (`hpe_instant_on`, `mock`)
- `tests/` — Bộ kiểm thử tự động `pytest` (state machine nguyên tử, Open Redirect/Fail-Closed, AST zero vendor branching, `mock` adapter & mô phỏng mở rộng đa hãng)
- `nginx/` — Cấu hình Nginx TLS reverse proxy (`HTTPS 443`)
- `docker-compose.yml` — Khởi chạy `nginx`, `fastapi-portal`, `postgres` (`internal_db_net`) và profile tùy chọn `--profile radius`

Các lệnh kiểm chứng tiêu chuẩn trên Ubuntu Lab VM (`ubuntu-docker-lab`, sau khi hợp nhất mã nguồn):

```bash
# Kiểm tra đồng bộ đồng hồ UTC cho đối chiếu log (±5s)
timedatectl status   # Kỳ vọng: Time zone: Etc/UTC, NTP service: active, System clock synchronized: yes

# Chạy unit/integration test tự động (state machine, Fail-Closed, Open Redirect, mock adapter)
pytest

# Dựng và dừng stack dịch vụ PoC (khuyến nghị chạy qua Docker để đồng nhất Python 3.12-slim & PG 16)
docker compose up -d
docker compose down
```

---

## 5. Quy tắc bảo mật & Quản trị tài liệu

- **Tuyệt đối không commit** file `.env`, secret, API key, RADIUS shared secret, token, dữ liệu PII hoặc địa chỉ MAC thật của người dùng/thiết bị cá nhân lên repository.
- **Quản trị nhánh & nghiệm thu:** Không merge `integration/poc-core`, `feat/poc-scaffold` hay `feat/db-schema-and-adapter-contract` vào `main` và không gắn tag `v0.1.0-poc` khi chưa có phê duyệt của PO tại Review #1; kết quả `pytest` trên `mock` chỉ xác minh logic phần mềm cục bộ và **không thay thế** Gate `3/3` OS trên **HPE Networking Instant On AP22** thật.
- Mọi ảnh chụp, log và bằng chứng đối chiếu trước khi chia sẻ phải đi qua quy trình ẩn dữ liệu (**redaction**) tại [Planning/04-test-matrix-and-acceptance.md](./Planning/04-test-matrix-and-acceptance.md).
