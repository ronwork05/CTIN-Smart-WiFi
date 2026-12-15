# CTIN-Smart-WiFi

**CTIN Smart WiFi V1.0 (PoC)** — Giải pháp WiFi Marketing cho thuê theo dự án.

> **Trạng thái hiện tại (cập nhật 15/12/2026):** **Review #1 Passed & Đã đóng hoàn toàn (`A-01`, `A-03`, `A-04`) — nhánh `main` (`620bee8`, baseline `v0.1.0-poc`)** đã hợp nhất `integration/poc-core` + `feat/portal-url-lab-readiness` (**`114/114` `pytest`**, **`11/11` `verify_portal_url.sh --cacert` E2E** trên `ubuntu-docker-lab`; `1 Dev`, Entry Gate kích hoạt từ `15/12/2026`), giữ `HpeInstantOnAdapter` ở dạng **Fail-Closed stub `503`**. Sau Review #1, nhánh **`feat/ap22-branch-a-adapter-and-radius`** (tích hợp sạch `feat/ap22-t07-t08-runbook` + `feat/log-reconcile-and-redaction`) đã ghi nhận kết quả đo `T08` trên **HPE Networking Instant On AP22** (`S/N: CNTGKPP0G4`, SKU `R4W02A`, firmware runtime `3.4.2.0`, uplink `CTIN-HCM-CORE.ctin.vn`, `Type: External`), nhận phê duyệt PO (`T09`) cho **Nhánh A (`HTML_FORM_POST` + FreeRADIUS `UDP 1812/1813`)**, triển khai `HpeInstantOnAdapter`, profile FreeRADIUS, script đối chiếu log `UTC ±5s` & redaction (**`122/122` `pytest` passed**). **Nhánh này chưa merge lên `main`** — đang chờ chạy E2E `--profile radius` trên `ubuntu-docker-lab`, hoàn tất cấu hình/kiểm thử AP22 thật (`3/3` OS, `TC-A..E`) và qua cổng dừng **Review #2 / PO phê duyệt**; các thông số mạng/VLAN/IP/ACL/log Cloud Portal/Rollback còn lại giữ **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`**. *(Hạ tầng `ubuntu-docker-lab`: `Ubuntu 26.04.1 LTS`, `4 vCPU`, `3.3 GiB RAM`, `48 GB Disk`, Python `3.14.4` + `~/.venv`, Docker `29.10.1`, Compose `v5.8.1`, `Etc/UTC` + `NTP synchronized: yes`).*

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
  - **PostgreSQL (`postgres:16-alpine` trên `internal_db_net` với `internal: true`):** Cô lập hoàn toàn trên mạng nội bộ Docker (tách biệt với `edge_net`), không publish port ra ngoài host VM; lưu 4 bảng cốt lõi (`projects`, `deployment_sites`, `portal_sessions`, `audit_events`). Trên nhánh `feat/ap22-branch-a-adapter-and-radius`, bổ sung `003_radius_accounting.sql` (`radacct`, `radpostauth` luôn ghi `[REDACTED]` cho `pass`) và `004_seed_ap22_lab.sql` (seed 3 site AP22 `CTIN-SmartWiFi-Lab::{CTIN-Lab-DemoA,CTIN-Lab-DemoB,Guest-Lab}` với `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]`).
  - **FreeRADIUS (tùy chọn `--profile radius`):** Lắng nghe `UDP 1812` (Auth, `RFC 2865`) và `UDP 1813` (Accounting `Start`/`Interim-Update`/`Stop`, `RFC 2866`), tách biệt hoàn toàn khỏi Guest VLAN và chỉ mở cho mạng quản trị AP22/lab khi cấu hình RADIUS được xác minh & PO duyệt (đã chuẩn bị cấu hình container & SQL queries trên `feat/ap22-branch-a-adapter-and-radius`, yêu cầu `RADIUS_SHARED_SECRET` / `POSTGRES_PASSWORD` khác `CHANGE_ME*`).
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

Tính đến ngày **15/12/2026**, Review #1 đã đóng hoàn toàn (`A-01`, `A-03`, `A-04`) trên **`main` (`620bee8`, giữ tag baseline `v0.1.0-poc`)**. Các nhánh phát triển tiếp theo cho AP22 Nhánh A, runbook `T07–T08` và đối chiếu log đã được tích hợp sạch lên nhánh **`feat/ap22-branch-a-adapter-and-radius`** và đang **dừng chờ kiểm chứng `--profile radius` trên lab + test AP22 thật + cổng dừng Review #2 / PO phê duyệt** trước khi hợp nhất lên `main`:

| Nhánh / Tag | Commit / Mốc | Phạm vi hiện có | Kết quả kiểm chứng | Trạng thái quản trị |
| :--- | :---: | :--- | :--- | :--- |
| `main` (baseline `v0.1.0-poc`) | `620bee8` (*PO Approved 15/12*) | Đã hợp nhất `integration/poc-core` + `feat/portal-url-lab-readiness` (`app/`, `tests/`, `nginx/`, `docker-compose.yml`, `Dockerfile --no-access-log`, `scripts/`, `docs/`, `Planning/`) | `pytest -v`: **114/114 passed** + **11/11 E2E Local CA** trên `ubuntu-docker-lab` *(không thay thế Gate AP22)* | **Active Protected Baseline** (`hpe_instant_on` giữ stub `503`) |
| `feat/ap22-branch-a-adapter-and-radius` | *Head hiện tại* | Hợp nhất sạch `feat/ap22-t07-t08-runbook` + `feat/log-reconcile-and-redaction`; hiện thực `HpeInstantOnAdapter` Nhánh A (`HTML_FORM_POST` + `RADIUS_AUTH`), `freeradius/` (`UDP 1812/1813`), `003_radius_accounting.sql`, `004_seed_ap22_lab.sql`, cập nhật `verify_portal_url.sh` | `pytest -v`: **122/122 passed** (cục bộ SQLite/AST/hygiene); **chưa chạy** E2E `--profile radius` & Gate AP22 thật | **Pending Lab E2E & Review #2 / PO Approval — Chưa merge vào `main`** |
| `feat/log-reconcile-and-redaction` | `d86d848` | Công cụ đối chiếu log `UTC ±5s` (`TC-D01/D02`) & redaction 5 bước (`scripts/reconcile_and_redact_logs.py`) | Đã bao gồm trong **122/122 `pytest`** | Đã gộp vào `feat/ap22-branch-a-adapter-and-radius` |
| `feat/ap22-t07-t08-runbook` | `5ff58f4` | Runbook thực thi `T07–T08` (`docs/ap22-t07-t08-execution-runbook.md`), chốt đường đi VirtualBox Bridged + Tagged Guest VLAN + Internal DNS + Local Root CA | Đã gộp vào `feat/ap22-branch-a-adapter-and-radius` (`b43e29f`) | Đã gộp vào `feat/ap22-branch-a-adapter-and-radius` |
| `feat/portal-url-lab-readiness` *(đã gộp lên `main`)* | `8c46d99` | Chuẩn hóa LF, `--no-access-log`, Local Lab Root CA ([gen_lab_local_ca.sh](./scripts/gen_lab_local_ca.sh)), E2E `--cacert` ([verify_portal_url.sh](./scripts/verify_portal_url.sh)), runbook [lab-portal-url-and-ap22-checklist.md](./docs/lab-portal-url-and-ap22-checklist.md) | `pytest -v`: **114/114 passed** · `verify_portal_url.sh`: **11/11 PASS** | Đã hợp nhất (`--no-ff`) vào `main` (`620bee8`) |
| `integration/poc-core` *(đã gộp lên `main`)* | `50b975b` | Nhánh tích hợp hợp nhất `feat/poc-scaffold` (`ac6dffd`) & `feat/db-schema-and-adapter-contract` (`cc69917`) | `pytest -v`: **106/106 passed** | Đã hợp nhất vào `main` (`v0.1.0-poc`, `4b1405a`) |

### Lộ trình kiểm chứng trên `ubuntu-docker-lab` & Tích hợp AP22 thật

1. **Hoàn tất E2E `--profile radius` trên `ubuntu-docker-lab` (`TC-E02` mở rộng):** Baseline trên `main` (`620bee8`) đã pass **11/11 E2E Local CA** trên **PostgreSQL 16 + Nginx TLS 443 + FastAPI**. Bước tiếp theo trên `feat/ap22-branch-a-adapter-and-radius` là nạp `003_radius_accounting.sql` + `004_seed_ap22_lab.sql` (chạy `docker compose down -v` nếu tạo lại volume sạch hoặc nạp thủ công qua `psql`), dựng `docker compose --profile radius up -d --build` với `.env` hợp lệ (`APP_ENV=lab`, `MAC_HASH_SECRET`, `RADIUS_SHARED_SECRET`), kiểm tra `radtest` & chạy `./scripts/verify_portal_url.sh --cacert ...`. *(Lưu ý: container dùng `python:3.12-slim` trong khi host dùng Python `3.14.4` — luôn chạy kiểm thử tái lập qua Docker Compose).*
2. **Tham vấn hạ tầng lab cùng Cố vấn Network — Anh Nam (`A-02`, `A-05`, `A-06`):** Khóa thông số vật lý cho đường đi đã chốt (VirtualBox Adapter 2 `Bridged Adapter` IP tĩnh `<lab-ip>`, 1 Tagged Guest VLAN `<guest-vlan-id>` cho `CTIN-Lab-DemoA`/`CTIN-Lab-DemoB`, bản ghi DNS nội bộ `<portal-domain> -> <lab-ip>`, Local Lab Root CA `lab-root-ca.crt` cài lên `iOS`/`Android`/`Windows`, ACL/UFW cô lập 2 lớp & mở `UDP 1812/1813` chỉ giữa `<ap22-mgmt-ip>` ↔ `<lab-ip>`, snapshot Rollback `TC-E03`) theo [docs/ap22-t07-t08-execution-runbook.md](./docs/ap22-t07-t08-execution-runbook.md).
3. **Kiểm thử phần cứng thật (`3/3` OS) & Review #2 / Review #3:** Kiểm chứng luồng Nhánh A đầu tiên trên AP22 thật (`CNTGKPP0G4`, firmware `3.4.2.0`), chạy đối chiếu log `UTC ±5s` + redaction 5 bước bằng [reconcile_and_redact_logs.py](./scripts/reconcile_and_redact_logs.py) (`TC-D01/D02`), dừng chờ **Review #2 / PO duyệt** để hợp nhất vào `main`, sau đó hoàn tất Gate **`3/3` OS (`iOS`/`Android`/`Windows`)**, Fail-Closed (`TC-C01..C06`), tái lập độc lập (`TC-E01`) và Rollback (`TC-E03`) tại **Review #3**.

Cấu trúc thư mục chính của repository:

- `app/` — FastAPI core (`routers/`, `services/`, `logging_config.py`), PostgreSQL DDL/repository/state machine (`db/` gồm `003_radius_accounting.sql` & `004_seed_ap22_lab.sql` trên Nhánh A), `VendorAdapter` (`hpe_instant_on`, `mock`)
- `tests/` — Bộ kiểm thử tự động `pytest` (state machine nguyên tử, Open Redirect/Fail-Closed, AST zero vendor branching, readiness Nginx/Compose/scripts, `mock`/`hpe_instant_on` & đối chiếu log/redaction)
- `nginx/` — Cấu hình Nginx TLS reverse proxy (`HTTPS 443`)
- `freeradius/` *(trên nhánh `feat/ap22-branch-a-adapter-and-radius`)* — Image, entrypoint fail-closed và template SQL FreeRADIUS (`UDP 1812/1813`)
- `docs/` & `scripts/` — Runbook & Phiếu đối chiếu lab AP22 ([lab-portal-url-and-ap22-checklist.md](./docs/lab-portal-url-and-ap22-checklist.md), [ap22-t07-t08-execution-runbook.md](./docs/ap22-t07-t08-execution-runbook.md)), script tạo cert smoke-test SAN ([gen_lab_tls_cert.sh](./scripts/gen_lab_tls_cert.sh)), Local Lab Root CA ([gen_lab_local_ca.sh](./scripts/gen_lab_local_ca.sh)), kiểm tra `Portal URL` ([verify_portal_url.sh](./scripts/verify_portal_url.sh)), kiểm chứng Branch A + FreeRADIUS ([verify_branch_a_radius.sh](./scripts/verify_branch_a_radius.sh)) và đối chiếu log/redaction ([reconcile_and_redact_logs.py](./scripts/reconcile_and_redact_logs.py))
- `docker-compose.yml` — Khởi chạy `nginx`, `fastapi-portal`, `postgres` (`internal_db_net`) và profile tùy chọn `--profile radius`

Các lệnh kiểm chứng tiêu chuẩn trên Ubuntu Lab VM (`ubuntu-docker-lab`):

```bash
# Kiểm tra đồng bộ đồng hồ UTC cho đối chiếu log (±5s)
timedatectl status   # Kỳ vọng: Time zone: Etc/UTC, NTP service: active, System clock synchronized: yes

# Chạy unit/integration test tự động (state machine, Fail-Closed, Open Redirect, mock/hpe_instant_on adapter)
pytest

# Dựng stack, kiểm tra Portal URL (HTTPS 443) với Local Lab Root CA (hoặc --insecure) và dừng stack
docker compose up -d --build
./scripts/verify_portal_url.sh --domain portal.lab.local --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt
# Khi bật thêm FreeRADIUS Nhánh A (UDP 1812/1813):
# docker compose --profile radius up -d --build
# ./scripts/verify_branch_a_radius.sh --domain portal.lab.local --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt
docker compose down
```

---

## 5. Quy tắc bảo mật & Quản trị tài liệu

- **Tuyệt đối không commit** file `.env`, secret, API key, RADIUS shared secret, token, dữ liệu PII hoặc địa chỉ MAC thật của người dùng/thiết bị cá nhân lên repository.
- **Quản trị nhánh & nghiệm thu:** Mọi thay đổi mới phải phát triển trên nhánh riêng, chạy pass `pytest` / E2E và qua rà soát trước khi hợp nhất vào `main` (chỉ gắn tag mới khi được PO phê duyệt); kết quả `pytest` trên `mock` chỉ xác minh logic phần mềm cục bộ và **không thay thế** Gate `3/3` OS trên **HPE Networking Instant On AP22** thật.
- Mọi ảnh chụp, log và bằng chứng đối chiếu trước khi chia sẻ phải đi qua quy trình ẩn dữ liệu (**redaction**) tại [Planning/04-test-matrix-and-acceptance.md](./Planning/04-test-matrix-and-acceptance.md).
