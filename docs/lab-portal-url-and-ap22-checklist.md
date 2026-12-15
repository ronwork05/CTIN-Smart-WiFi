# Runbook `Portal URL` (`ubuntu-docker-lab`) & Phiếu Đối Chiếu Lab AP22 — CTIN Smart WiFi V1.0 (PoC)

Tài liệu này hướng dẫn dựng và kiểm chứng **`Portal URL`** (`https://<portal-domain>/portal`) trên máy chủ **`ubuntu-docker-lab`** sau mốc **Review #1 (`v0.1.0-poc`)**, đồng thời cung cấp **Phiếu đối chiếu kỹ thuật** để **Chủ dự án / Reviewer tổng (PO)** tự duyệt/xử lý các phần chuẩn và **chỉ tham vấn Anh Nam (Hỗ trợ & Cố vấn Network)** cho các thông số đặc thù hạ tầng mạng, DNS/TLS, Walled Garden và External Captive Portal trên **HPE Networking Instant On AP22** không thể tự quyết.

> **Nguyên tắc an toàn & chống suy diễn:**
> - **Không bịa** địa chỉ IP, FQDN nội bộ CTIN, chứng chỉ, secret hoặc tên query parameter của AP22. Mọi thông số hạ tầng lab chưa xác minh giữ nguyên trạng thái **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** và dùng placeholder `https://<portal-domain>/portal`.
> - Giữ nguyên **Fail-Closed**, kiểm tra chống **Open Redirect** (`https` + `allowed_grant_hosts`), và **không rẽ nhánh `if vendor == ...`** trong FastAPI.
> - Tuyệt đối **không commit** `.env`, chứng chỉ/khóa riêng tư (`*.crt`, `*.key`, `*.pem`), PII hoặc địa chỉ MAC thật lên Git.

---

## 1. Hiện trạng `Portal URL` & Thiết bị AP22 sau Review #1 (`v0.1.0-poc`)

- **URL chuẩn của Captive Portal:**
  - Entry mặc định: `https://<portal-domain>/portal` *(đọc `DEFAULT_VENDOR` từ `.env`; giữ `mock` khi smoke-test phần mềm, chỉ chuyển `hpe_instant_on` sau khi đo xong AP22 và PO phê duyệt).*
  - Entry theo vendor: `https://<portal-domain>/portal/{vendor_code}` (`/portal/mock` hoạt động với seed giả lập; `/portal/hpe_instant_on` hiện **cố ý Fail-Closed `503`** `hpe_instant_on_unverified`).
  - Xử lý quyết định: `POST https://<portal-domain>/portal/decision`.
  - Healthcheck nội bộ / reverse proxy: `https://<portal-domain>/healthz`.

| Hạng mục | Giá trị đã xác minh (`lab-verified`) | Phần còn `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` |
| :--- | :--- | :--- |
| **Phần cứng AP22** | `HPE Networking Instant On AP22` (`APIN0505` / SKU `R4W02A`, S/N thân máy `CNTGKPP0G4`, MAC thân máy đã che `A8:BA:25:XX:XX:XX`) | — |
| **Firmware & Uplink** | Firmware runtime trên Cloud Portal: **`3.4.2.0`** · Uplink: **`CTIN-HCM-CORE.ctin.vn`** | Chế độ quản lý (`Private Network Mode` hay `Router Mode`) |
| **Guest Portal trên Cloud Portal** | Đang chọn **`Type: External`** | `Portal URL` thực tế (`https://<portal-domain>/portal`), `Allowed Domains` (Walled Garden), tắt hoàn toàn Fail-Open/Bypass |
| **Cơ chế AAA & Redirect Params** | Adapter `HpeInstantOnAdapter` giữ dạng Fail-Closed stub `503` | Chốt Nhánh A (RADIUS `UDP 1812/1813` + Accounting `RFC 2865/2866`) hay Nhánh B (browser-driven), tên query params redirect, `allowed_grant_hosts`, ánh xạ `proj-demo-a` (`site-a-lab-01`) & `proj-demo-b` (`site-b-lab-02`) |
| **Lab VM (`ubuntu-docker-lab`)** | Python `3.14.4` + `~/.venv`, Docker `29.10.1`, Compose `v5.8.1`, Git `2.53.0`, `Etc/UTC` + NTP | FQDN `<portal-domain>`, IP tĩnh, Firewall Guest VLAN (`TCP 443`), chứng chỉ TLS tin cậy cho CNA `3/3` OS |

---

## 2. Runbook dựng & kiểm chứng `Portal URL` trên `ubuntu-docker-lab`

### Bước 2.1 — Lấy mã nguồn nhánh mới nhất
```bash
git fetch origin
git checkout feat/portal-url-lab-readiness
git pull --ff-only origin feat/portal-url-lab-readiness
```
*(Nếu chỉ kiểm tra baseline Review #1 đã chốt, có thể kiểm tra trên tag `v0.1.0-poc`; nhánh `feat/portal-url-lab-readiness` bổ sung sẵn header `@fail_closed` và 2 script kiểm chứng trong `scripts/`.)*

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

### Bước 2.3 — Chuẩn bị chứng chỉ TLS trong `nginx/certs/` (chọn 1 trong 2 nhánh)

- **Nhánh 1 — Chỉ smoke-test nội bộ trên `ubuntu-docker-lab` (self-signed có SAN):**
  ```bash
  ./scripts/gen_lab_tls_cert.sh <portal-domain>
  ```
  > **Cảnh báo:** Chứng chỉ self-signed **KHÔNG** đạt chuẩn cho **Captive Network Assistant (CNA)** trên `iOS` / `Android` / `Windows`. Chỉ dùng để test `curl` / Docker Compose nội bộ trên VM.

- **Nhánh 2 — Kiểm thử CNA thật trên `iOS` / `Android` / `Windows` qua AP22:**
  - Đặt fullchain chứng chỉ do **CA tin cậy** cấp (Internal CA CTIN đã cài root cert lên 3 thiết bị test lab, hoặc Public CA như Let's Encrypt DNS-01 — hiện `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`) có **SAN khớp chính xác `<portal-domain>`** vào:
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
| **1** | **FQDN `<portal-domain>` & IP `ubuntu-docker-lab`** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Tên miền chính thức và IP tĩnh của `ubuntu-docker-lab` mà máy khách ở **Guest VLAN** phân giải được DNS và truy cập được cổng `TCP 443`. |
| **2** | **Guest SSID / Guest VLAN / DHCP / DNS & Firewall ACL** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Cô lập Guest VLAN hoàn toàn khỏi mạng nội bộ CTIN (`CTIN-HCM-CORE.ctin.vn`), SSH VM, PostgreSQL, IP quản trị AP22 và cổng RADIUS `UDP 1812/1813`. Trước cấp quyền chỉ mở DNS, DHCP và `HTTPS 443` tới `ubuntu-docker-lab`. |
| **3** | **Chứng chỉ TLS tin cậy cho CNA (`3/3` OS)** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Chốt phương án CA (Public CA như Let's Encrypt DNS-01 hoặc Internal CA đã cài root cert trên iOS/Android/Windows test) có **SAN khớp `<portal-domain>`**. Không dùng self-signed cho bài test CNA `TC-A01..A03`. |
| **4** | **`Allowed Domains` (Walled Garden) trên AP22** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Danh sách domain tối thiểu trong Cloud Portal (`Guest Portal -> Allowed Domains`), bắt buộc chứa `<portal-domain>` và chỉ mở các domain thật sự cần thiết để CNA bật trang chào. |
| **5** | **Chế độ quản lý & Tắt Fail-Open / Bypass trên AP22** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Xác nhận `Private Network Mode` hay `Router Mode` trên AP22 (`CNTGKPP0G4`, firmware `3.4.2.0`), và xác minh **tắt hoàn toàn Fail-Open / Bypass** khi Portal/DB/RADIUS gián đoạn (`TC-C05`). |
| **6** | **Cơ chế AAA & `Session-Timeout` & Nguồn xuất log** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Chốt **Nhánh A** (`RADIUS UDP 1812/1813` Auth + Accounting `Start`/`Interim-Update`/`Stop` theo `RFC 2865/2866`) hoặc **Nhánh B** (browser-driven), thời lượng phiên mạng (`Session-Timeout`), và nguồn/múi giờ log Cloud Portal/AP22 để đối chiếu `UTC ±5s` (`TC-D01/D02`). |
| **7** | **Quy trình bắt tham số redirect AP22 & Ánh xạ 2 dự án** | `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` | Khi thử nối SSID khách trên AP22 với `Portal URL = https://<portal-domain>/portal/hpe_instant_on`, bắt URL redirect thực tế bằng **DevTools / Network trên máy test lab** (hoặc bắt gói ngắn hạn có redaction trước khi chia sẻ — **không** đổi `nginx/nginx.conf` sang `$request_uri` vĩnh viễn để tránh ghi token/PII vào access log). Từ đó chốt danh sách query params cho `parse_entry_request()`, `allowed_grant_hosts` và ánh xạ `proj-demo-a` (`site-a-lab-01`) / `proj-demo-b` (`site-b-lab-02`). |
