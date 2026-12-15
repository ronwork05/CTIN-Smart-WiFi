# Runbook `Portal URL` (`ubuntu-docker-lab`) & Phiếu Đối Chiếu Lab AP22 — CTIN Smart WiFi V1.0 (PoC)

Tài liệu này hướng dẫn dựng và kiểm chứng **`Portal URL`** (`https://<portal-domain>/portal`) trên máy chủ **`ubuntu-docker-lab`** sau mốc **Review #1 (`v0.1.0-poc`)**, đồng thời cung cấp **Phiếu đối chiếu kỹ thuật** để **Chủ dự án / Reviewer tổng (PO)** tự duyệt/xử lý các phần chuẩn và **chỉ tham vấn Anh Nam (Hỗ trợ & Cố vấn Network)** cho các thông số đặc thù hạ tầng mạng, DNS/TLS, Walled Garden và External Captive Portal trên **HPE Networking Instant On AP22** không thể tự quyết.

> **Runbook thực thi T07–T08:** Sau khi có thông số IP/VLAN/DNS lab từ Anh Nam, xem hướng dẫn thao tác từng bước trên VirtualBox, HPE Instant On Cloud Portal, cài Local CA lên thiết bị test và Phiếu ghi kết quả đo `T08` tại [ap22-t07-t08-execution-runbook.md](./ap22-t07-t08-execution-runbook.md).

> **Nguyên tắc an toàn & chống suy diễn:**
> - **Không bịa** địa chỉ IP, FQDN nội bộ CTIN, chứng chỉ, secret hoặc tên query parameter của AP22. Mọi thông số hạ tầng lab chưa xác minh giữ nguyên trạng thái **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** và dùng placeholder `https://<portal-domain>/portal`.
> - Giữ nguyên **Fail-Closed**, kiểm tra chống **Open Redirect** (`https` + `allowed_grant_hosts`), và **không rẽ nhánh `if vendor == ...`** trong FastAPI.
> - Tuyệt đối **không commit** `.env`, chứng chỉ/khóa riêng tư (`*.crt`, `*.key`, `*.pem`), PII hoặc địa chỉ MAC thật lên Git.

---

## 1. Hiện trạng `Portal URL` & Thiết bị AP22 sau Review #1 (`v0.1.0-poc`)

- **URL chuẩn của Captive Portal:**
  - Entry mặc định: `https://<portal-domain>/portal` *(đọc `DEFAULT_VENDOR` từ `.env`; giữ `mock` khi smoke-test phần mềm, chỉ chuyển `hpe_instant_on` sau khi đo xong AP22 và PO phê duyệt).*
  - Entry theo vendor: `https://<portal-domain>/portal/{vendor_code}` (`/portal/mock` hoạt động với seed giả lập; trên **`main` `620bee8`**, `/portal/hpe_instant_on` cố ý giữ **Fail-Closed `503`** `hpe_instant_on_unverified`; trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** sau đo `T08`/`T09`, `/portal/hpe_instant_on` xử lý Nhánh A — trả `400` khi thiếu query params, `403` khi sai site/whitelist và `200` + `HTML_FORM_POST` khi hợp lệ).
  - Xử lý quyết định: `POST https://<portal-domain>/portal/decision`.
  - Healthcheck nội bộ / reverse proxy: `https://<portal-domain>/healthz`.

| Hạng mục | Giá trị đã xác minh (`lab-verified`) | Phần còn `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` |
| :--- | :--- | :--- |
| **Phần cứng AP22** | `HPE Networking Instant On AP22` (`APIN0505` / SKU `R4W02A`, S/N thân máy `CNTGKPP0G4`, MAC thân máy đã che `A8:BA:25:XX:XX:XX`) | — |
| **Firmware & Uplink** | Firmware runtime trên Cloud Portal: **`3.4.2.0`** · Uplink: **`CTIN-HCM-CORE.ctin.vn`** | Chế độ quản lý mục tiêu PO chốt: **`Private Network Mode`** *(kiểm chứng xác nhận trên Cloud Portal khi thao tác `T07` — `TBD / Pending Lab`)* |
| **Guest Portal trên Cloud Portal** | Đang chọn **`Type: External`** | `Portal URL` thực tế (`https://<portal-domain>/portal`), 2 Guest SSID song song (`CTIN-Lab-DemoA` / `CTIN-Lab-DemoB`), `Allowed Domains` khởi đầu chỉ chứa `<portal-domain>`, tắt hoàn toàn Fail-Open/Bypass *(đang `TBD / Pending Lab`)* |
| **Cơ chế AAA & Redirect Params** | Trên `main` (`620bee8`): `HpeInstantOnAdapter` giữ dạng Fail-Closed stub `503`. Trên `feat/ap22-branch-a-adapter-and-radius` *(đã đo `T08` 15/12/2026 & PO chốt `T09`)*: query params (`cmd`, `mac`, `network`, `ip`, `apmac`, `site`, `post`, `url`), `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]`, **Nhánh A (`HTML_FORM_POST` + FreeRADIUS `UDP 1812/1813`, `Session-Timeout = 900s`)** | Kiểm chứng sống `FreeRADIUS` Auth/Accounting (`Start`/`Stop`) trên AP22 thật, đối chiếu log `UTC ±5s` Cloud Portal/AP22, test 2 SSID `proj-demo-a`/`proj-demo-b` & Gate `3/3` OS *(đang `TBD / Pending Lab`)* |
| **Lab VM (`ubuntu-docker-lab`)** | `Ubuntu 26.04.1 LTS` (`4 vCPU`, `3.3 GiB RAM`, `48 GB Disk`), Python `3.14.4` + `~/.venv`, Docker `29.10.1`, Compose `v5.8.1`, Git `2.53.0`, `Etc/UTC` + NTP | PO chốt đường triển khai `T07–T08`: **VirtualBox Bridged Adapter 2 (IP tĩnh dải quản trị/lab) + DNS nội bộ lab (`A` `<portal-domain>` -> `<lab-ip>`) + Local Lab Root CA (`gen_lab_local_ca.sh`, cài `lab-root-ca.crt` lên 3 OS test)** *(Let's Encrypt DNS-01 giữ dự phòng nếu sau này có public domain)*; FQDN `<portal-domain>`, IP tĩnh `<lab-ip>` & Guest VLAN (`TCP 443`) *(đang `TBD / Pending Lab`)* |

---

## 2. Runbook dựng & kiểm chứng `Portal URL` trên `ubuntu-docker-lab`

### Bước 2.1 — Lấy mã nguồn nhánh phù hợp
```bash
git fetch origin
# Kiểm tra baseline đã duyệt Review #1 (stub 503 cho hpe_instant_on, 11/11 Local CA E2E):
git checkout main
git pull --ff-only origin main

# Hoặc chuyển sang nhánh Nhánh A (khi kiểm thử FreeRADIUS 1812/1813 + AP22 thật trước Review #2):
# git checkout feat/ap22-branch-a-adapter-and-radius
```
*(Nếu tái sử dụng volume `postgres_data` cũ từ `main` khi chuyển sang `feat/ap22-branch-a-adapter-and-radius`, chạy `docker compose down -v` trước `up` hoặc nạp bổ sung `003_radius_accounting.sql` & `004_seed_ap22_lab.sql` vào DB để Postgres khởi tạo bảng `radacct`/`radpostauth` và site AP22.)*

### Bước 2.2 — Tạo `.env` cục bộ trên `ubuntu-docker-lab` (KHÔNG commit)
```bash
cp .env.example .env
chmod 600 .env
```
Mở `.env` và cập nhật tối thiểu các trường sau:
- `APP_ENV=lab`
- `POSTGRES_PASSWORD=<mật-khẩu-mạnh-ngẫu-nhiên>` và thay mật khẩu tương ứng trong `DATABASE_URL`
- `MAC_HASH_SECRET=<chuỗi-ngẫu-nhiên-32-byte>` (sinh bằng `openssl rand -hex 32`)
- `DEFAULT_VENDOR=mock` và `ENABLE_MOCK_AP_ENDPOINT=true` trong lúc smoke-test stack (`TC-E01`, `TC-E02`).

> **Lưu ý Fail-Closed khi khởi động:** Trong [app/config.py](../app/config.py), khi `APP_ENV` khác `development`/`dev`/`local`, FastAPI **từ chối khởi động** nếu `MAC_HASH_SECRET` còn trống, dùng giá trị mặc định, hoặc bắt đầu bằng `CHANGE_ME_`.

### Bước 2.3 — Chuẩn bị chứng chỉ TLS trong `nginx/certs/` (chọn 1 trong 3 nhánh)

- **Nhánh 1 — Chỉ smoke-test nội bộ trên `ubuntu-docker-lab` (self-signed có SAN):**
  ```bash
  ./scripts/gen_lab_tls_cert.sh <portal-domain>
  ```
  > **Cảnh báo:** Chứng chỉ self-signed **KHÔNG** đạt chuẩn cho **Captive Network Assistant (CNA)** trên `iOS` / `Android` / `Windows`. Chỉ dùng để test `curl` / Docker Compose nội bộ trên VM.

- **Nhánh 1b — Local Lab Root CA (không cần public domain — test TLS tin cậy cục bộ & tùy chọn cài Root CA cho thiết bị test lab):**
  ```bash
  ./scripts/gen_lab_local_ca.sh portal.lab.local --force
  ```
  > Sinh `nginx/certs/lab-ca/lab-root-ca.crt` và fullchain `nginx/certs/portal.crt` chuẩn `serverAuth` + SAN. Khi cần test CNA trên máy lab mà chưa có public domain, **chỉ cài `nginx/certs/lab-ca/lab-root-ca.crt`** lên thiết bị test (tuyệt đối **không** chia sẻ `.key` và **không** commit `nginx/certs/`).

- **Nhánh 2 — Kiểm thử CNA thật trên `iOS` / `Android` / `Windows` qua AP22 (Public CA):**
  - Đặt fullchain chứng chỉ do **CA tin cậy** cấp (Public CA như Let's Encrypt DNS-01, hoặc Internal CA CTIN đã cài root cert lên 3 thiết bị test lab — hiện `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`) có **SAN khớp chính xác `<portal-domain>`** vào:
    - `nginx/certs/portal.crt` (`chmod 644`)
    - `nginx/certs/portal.key` (`chmod 600`)

### Bước 2.4 — Khởi chạy stack & chạy kiểm chứng tự động
```bash
# 1. Xác nhận đồng hồ hệ thống UTC (±5s)
timedatectl status

# 2. Dựng stack (Nginx HTTPS 443 + FastAPI + PostgreSQL nội bộ)
docker compose up -d --build
docker compose ps

# 3a. Nếu đang dùng Nhánh 1 (self-signed smoke-test):
./scripts/verify_portal_url.sh --domain <portal-domain> --ip <lab-ip> --insecure

# 3a-bis. Nếu đang dùng Nhánh 1b (Local Lab Root CA — test đầy đủ TLS chain + luồng Decision E2E):
./scripts/verify_portal_url.sh --domain portal.lab.local --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt

# 3b. Nếu đang dùng Nhánh 2 (chứng chỉ CA tin cậy thật):
./scripts/verify_portal_url.sh --domain <portal-domain>
```

> **Lưu ý kỹ thuật về Nginx Fail-Closed (`proxy_intercept_errors on`):**
> Trong [nginx/conf.d/portal.conf](../nginx/conf.d/portal.conf), Nginx bật `proxy_intercept_errors on` để chặn mọi lỗi `502/503/504` từ upstream thành phản hồi chuẩn `503 text/plain` (`Portal service unavailable (Fail-Closed).`) kèm `Cache-Control: no-store`, `X-Request-ID` và các security header. Do đó khi gọi `GET https://<portal-domain>/portal/hpe_instant_on` qua Nginx, trình duyệt/curl nhận `503 text/plain` — để xem mã lỗi chi tiết (`hpe_instant_on_unverified`), kiểm tra log JSON của FastAPI:
> ```bash
> docker compose logs --tail=50 nginx fastapi-portal
> ```

Khi kết thúc phiên test, dừng stack bằng:
```bash
docker compose down
```

---

## 3. Phiếu đối chiếu & Danh mục cần chốt (PO duyệt; tham vấn Anh Nam — Cố vấn Network khi cần phần hạ tầng)

Toàn bộ các mục dưới đây hiện ở trạng thái **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** trước khi gắn `https://<portal-domain>/portal` lên HPE Instant On Cloud Portal (`Guest Portal -> Type: External`) và lập trình `HpeInstantOnAdapter`:

| STT | Hạng mục cần chốt | Giá trị hiện tại | Yêu cầu kỹ thuật bắt buộc & Ghi chú đối chiếu |
| :---: | :--- | :--- | :--- |
| **1** | **FQDN `<portal-domain>` & IP `ubuntu-docker-lab`** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Phương án PO chốt (`15/12/2026`):** Dùng VirtualBox **Adapter 2 Bridged** gán **IP tĩnh `<lab-ip>` cùng dải quản trị/lab** (tách hẳn Guest VLAN) và tạo **bản ghi `A` trên DNS nội bộ lab** (`<portal-domain>`, ví dụ `portal.lab.local`) -> `<lab-ip>` để máy khách ở **Guest VLAN** phân giải và truy cập được cổng `TCP 443`. |
| **2** | **Guest SSID / Guest VLAN / DHCP / DNS & Firewall ACL** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Phương án PO chốt (`15/12/2026`):** Dùng **2 Guest SSID song song** (`CTIN-Lab-DemoA` cho `proj-demo-a`, `CTIN-Lab-DemoB` cho `proj-demo-b`) gán chung **1 Tagged Guest VLAN riêng** trên switch uplink (DHCP/DNS lab cấp; chưa cần `RFC 8910` Option 114 nếu chưa có sẵn). **Cô lập 2 lớp (`TC-C06`):** (1) bật Guest Network isolation trên Cloud Portal chỉ mở `TCP 443` tới `<lab-ip>`; (2) ACL/UFW chặn hoàn toàn Guest VLAN tới `CTIN-HCM-CORE.ctin.vn`, SSH VM (`22`), PostgreSQL (`5432`), IP quản trị AP22 và RADIUS `UDP 1812/1813` (chỉ mở `1812/1813` giữa `<ap22-mgmt-ip>` ↔ `<lab-ip>`). |
| **3** | **Chứng chỉ TLS tin cậy cho CNA (`3/3` OS)** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Phương án PO chốt (`15/12/2026`):** Dùng **Local Lab Root CA (`./scripts/gen_lab_local_ca.sh <portal-domain> --ip <lab-ip> --force`)** + cài file công khai `lab-root-ca.crt` lên 3 thiết bị test (`iOS`/`Android`/`Windows`) để chạy ngay không cần public domain *(tùy chọn nâng cấp sang Let's Encrypt DNS-01 nếu có public domain sau này)*. |
| **4** | **`Allowed Domains` (Walled Garden) trên AP22** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Phương án PO chốt (`15/12/2026`):** Danh sách `Allowed Domains` trên Cloud Portal khởi đầu **tối thiểu chỉ chứa `<portal-domain>`** (chỉ bổ sung thêm nếu đo CNA `3/3` OS thực sự yêu cầu). |
| **5** | **Chế độ quản lý, Fail-Open/Bypass & Snapshot Rollback** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Phương án PO chốt (`15/12/2026`):** AP22 (`CNTGKPP0G4`, firmware `3.4.2.0`) vận hành theo **`Private Network Mode`**, bắt buộc **tắt hoàn toàn Fail-Open / Bypass** (`TC-C05`), và chụp/ghi snapshot toàn bộ cấu hình AP22 + ACL hiện trạng trước khi chỉnh sửa để phục vụ **Rollback (`TC-E03`)**. |
| **6** | **Cơ chế AAA & `Session-Timeout` & Nguồn xuất log** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Đã chốt PO tại `T09` (`15/12/2026`) — Nhánh A (`RADIUS UDP 1812/1813` + Accounting `Start`/`Stop` theo `RFC 2865/2866`, `Session-Timeout = 900s` / `15 phút`)** trên `feat/ap22-branch-a-adapter-and-radius`; công cụ đối chiếu `UTC ±5s` sẵn sàng tại `scripts/reconcile_and_redact_logs.py`. Phần kiểm chứng sống `radacct` & định dạng/múi giờ log xuất trên Cloud Portal vẫn chờ chạy thực tế trên AP22 (`TC-D01/D02`). |
| **7** | **Quy trình bắt tham số redirect AP22 & Ánh xạ 2 dự án** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | **Đã đo `T08` (`15/12/2026`):** Bắt được query params (`cmd`, `mac`, `network`, `ip`, `apmac`, `site`, `post`, `url`), `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]` và khóa ánh xạ `ap_identifier = "<site>::<network>"` (seed trong `004_seed_ap22_lab.sql` trên `feat/ap22-branch-a-adapter-and-radius`). Phần kiểm chứng 2 SSID song song `CTIN-Lab-DemoA` / `CTIN-Lab-DemoB` trên AP22 thật vẫn chờ test `TC-B01/B02` (**không** đổi `nginx/nginx.conf` sang `$request_uri` vĩnh viễn). |
