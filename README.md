# CTIN-Smart-WiFi

**CTIN Smart WiFi V1.0 (PoC)** — Giải pháp WiFi Marketing cho thuê theo dự án.

> **Trạng thái hiện tại (cập nhật 15/12/2026):** **Review #1 Passed & Đã đóng hoàn toàn (PO Approved `A-01`, `A-03`, `A-04`) — đã hợp nhất sạch `integration/poc-core` lên `main`, gắn tag `v0.1.0-poc`, chốt `1 Dev` và kích hoạt chính thức Entry Gate từ 15/12/2026** (Chủ dự án / Reviewer tổng giữ toàn quyền quyết định; Anh Nam giữ vai trò Hỗ trợ & Cố vấn mảng Network). Trên phần cứng thật, **HPE Networking Instant On AP22** (`S/N: CNTGKPP0G4`, SKU `R4W02A`) đã online trên **HPE Instant On Cloud Portal** với **firmware runtime `3.4.2.0`**, uplink qua **`CTIN-HCM-CORE.ctin.vn`**, cấu hình Guest Portal **`Type: External`**; tuy nhiên thông số mạng/DNS/TLS/Walled Garden/AAA và query params redirect vẫn giữ **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`**. Nhánh chuẩn bị hiện tại **`feat/portal-url-lab-readiness`** bổ sung runbook dựng `Portal URL` (`https://<portal-domain>/portal`), phiếu tham vấn đặc thù hạ tầng gửi Anh Nam và script kiểm tra cho `ubuntu-docker-lab` trước khi chạy E2E (`TC-E01`, `TC-E02`) trên PostgreSQL 16 + Nginx TLS 443. *(Hạ tầng `ubuntu-docker-lab` đã hoàn tất điều kiện tiên quyết W1: Python `3.14.4` + `~/.venv`, `pytest 9.2.0`, Docker Engine `29.10.1` non-root, Docker Compose `v5.8.1`, Git `2.53.0`, `Etc/UTC` + NTP active).*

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

## 4. Trạng thái nhánh & Lộ trình triển khai sau Review #1

Tính đến ngày **15/12/2026**, Review #1 đã được PO phê duyệt và đóng hoàn toàn (`A-01`, `A-03`, `A-04`): nhánh `integration/poc-core` đã được hợp nhất (`--no-ff`) vào `main` và gắn tag **`v0.1.0-poc`**, chốt `1 Dev` và kích hoạt Entry Gate. Các bước chuẩn bị `Portal URL` (`https://<portal-domain>/portal`) cho `ubuntu-docker-lab` và phiếu tham vấn phần đặc thù hạ tầng gửi Anh Nam (Hỗ trợ & Cố vấn Network) được tách riêng trên nhánh **`feat/portal-url-lab-readiness`**:

| Nhánh / Tag | Commit / Mốc | Phạm vi hiện có | Kết quả kiểm chứng cục bộ | Trạng thái quản trị |
| :--- | :---: | :--- | :--- | :--- |
| `main` (`v0.1.0-poc`) | `v0.1.0-poc` | Hợp nhất sạch `integration/poc-core` (`app/`, `tests/`, `nginx/`, `docker-compose.yml`, `Planning/`, `.env.example`) | `pytest -v`: **106/106 passed** *(SQLite cục bộ + biên dịch SQL PostgreSQL)* | **Review #1 Passed (PO Approved)** — baseline PoC, chờ chạy E2E trên `ubuntu-docker-lab` |
| `feat/portal-url-lab-readiness` | *Nhánh chuẩn bị hiện tại* | Đồng bộ thông số AP22 `3.4.2.0` / `CTIN-HCM-CORE.ctin.vn` / `Type: External`, đóng `A-01`/`A-04` & kích hoạt Entry Gate `15/12/2026`, gia cố header `@fail_closed` Nginx, `.gitattributes` LF cho scripts, runbook [lab-portal-url-and-ap22-checklist.md](./docs/lab-portal-url-and-ap22-checklist.md), script [gen_lab_tls_cert.sh](./scripts/gen_lab_tls_cert.sh) & [verify_portal_url.sh](./scripts/verify_portal_url.sh) | `pytest -v`: **pass toàn bộ 112/112 tests** | **Sẵn sàng kéo lên `ubuntu-docker-lab`** để dựng & test `Portal URL` và tham vấn Anh Nam phần hạ tầng lab |
| `integration/poc-core` *(đã gộp lên `main`)* | `50b975b` | Nhánh tích hợp hợp nhất `feat/poc-scaffold` (`ac6dffd`) & `feat/db-schema-and-adapter-contract` (`cc69917`) | `pytest -v`: **106/106 passed** | Đã hợp nhất vào `main` (`v0.1.0-poc`) |

### Lộ trình kiểm chứng ngay trên `ubuntu-docker-lab` & Tích hợp AP22 thật

1. **Dựng & kiểm chứng E2E trên `ubuntu-docker-lab` (`TC-E01`, `TC-E02`):** Lưu ý `Dockerfile` sử dụng `python:3.12-slim` trong khi host `ubuntu-docker-lab` đang dùng Python `3.14.4` — mọi kiểm thử tái lập chạy qua Docker Compose để bảo đảm runtime đồng nhất, đồng thời thực thi kiểm thử E2E trên container **PostgreSQL 16 (tự chạy `001_schema.sql` & `002_seed_demo.sql`) + Nginx TLS 443 + FastAPI** với `APP_ENV=lab` và `MAC_HASH_SECRET` hợp lệ theo [docs/lab-portal-url-and-ap22-checklist.md](./docs/lab-portal-url-and-ap22-checklist.md) và [scripts/verify_portal_url.sh](./scripts/verify_portal_url.sh).
2. **Tham vấn hạ tầng lab cùng Cố vấn Network — Anh Nam (`A-02`, `A-05`, `A-06`):** Chốt các thông số đặc thù hạ tầng mạng lab không thể tự quyết (FQDN/IP `<portal-domain>`, chứng chỉ TLS tin cậy cho CNA `iOS`/`Android`/`Windows`, danh sách `Allowed Domains` (Walled Garden), cô lập Guest VLAN) để Chủ dự án tự duyệt và thực thi bắt tham số redirect thực tế trên **HPE Networking Instant On AP22** (`CNTGKPP0G4`, firmware `3.4.2.0`, `Type: External`).
3. **Tích hợp phần cứng thật (`hpe_instant_on`):** Chỉ triển khai `HpeInstantOnAdapter` (và `--profile radius` nếu chốt Nhánh A) sau khi thu thập đầy đủ thông số `lab-verified` trên AP22 và được PO phê duyệt.

Cấu trúc thư mục chính của repository:

- `app/` — FastAPI core (`routers/`, `services/`, `logging_config.py`), PostgreSQL DDL/repository/state machine (`db/`), `VendorAdapter` (`hpe_instant_on`, `mock`)
- `tests/` — Bộ kiểm thử tự động `pytest` (state machine nguyên tử, Open Redirect/Fail-Closed, AST zero vendor branching, readiness Nginx/Compose/scripts, `mock` adapter & mô phỏng mở rộng đa hãng)
- `nginx/` — Cấu hình Nginx TLS reverse proxy (`HTTPS 443`)
- `docs/` & `scripts/` — Runbook & Phiếu đối chiếu lab AP22 ([lab-portal-url-and-ap22-checklist.md](./docs/lab-portal-url-and-ap22-checklist.md)), script tạo cert smoke-test SAN ([gen_lab_tls_cert.sh](./scripts/gen_lab_tls_cert.sh)) và script kiểm tra `Portal URL` ([verify_portal_url.sh](./scripts/verify_portal_url.sh))
- `docker-compose.yml` — Khởi chạy `nginx`, `fastapi-portal`, `postgres` (`internal_db_net`) và profile tùy chọn `--profile radius`

Các lệnh kiểm chứng tiêu chuẩn trên Ubuntu Lab VM (`ubuntu-docker-lab`):

```bash
# Kiểm tra đồng bộ đồng hồ UTC cho đối chiếu log (±5s)
timedatectl status   # Kỳ vọng: Time zone: Etc/UTC, NTP service: active, System clock synchronized: yes

# Chạy unit/integration test tự động (state machine, Fail-Closed, Open Redirect, mock adapter)
pytest

# Dựng stack, kiểm tra Portal URL (HTTPS 443) và dừng stack
docker compose up -d --build
./scripts/verify_portal_url.sh --domain <portal-domain> --ip <lab-ip> --insecure   # smoke-test với self-signed cert
docker compose down
```

---

## 5. Quy tắc bảo mật & Quản trị tài liệu

- **Tuyệt đối không commit** file `.env`, secret, API key, RADIUS shared secret, token, dữ liệu PII hoặc địa chỉ MAC thật của người dùng/thiết bị cá nhân lên repository.
- **Quản trị nhánh & nghiệm thu:** Mọi thay đổi mới phải phát triển trên nhánh riêng, chạy pass `pytest` / E2E và qua rà soát trước khi hợp nhất vào `main` (chỉ gắn tag mới khi được PO phê duyệt); kết quả `pytest` trên `mock` chỉ xác minh logic phần mềm cục bộ và **không thay thế** Gate `3/3` OS trên **HPE Networking Instant On AP22** thật.
- Mọi ảnh chụp, log và bằng chứng đối chiếu trước khi chia sẻ phải đi qua quy trình ẩn dữ liệu (**redaction**) tại [Planning/04-test-matrix-and-acceptance.md](./Planning/04-test-matrix-and-acceptance.md).
