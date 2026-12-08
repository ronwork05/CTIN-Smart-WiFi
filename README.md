# CTIN-Smart-WiFi

**CTIN Smart WiFi V1.0 (PoC)** — Giải pháp WiFi Marketing cho thuê theo dự án.

> **Trạng thái hiện tại:** **Planning (`Draft — chờ Review #1 / PO Approval`)**. Bộ khung mã nguồn khởi tạo (`app/`, `tests/`, `nginx/`, `docker-compose.yml`) và việc cập nhật `PROJECT_CONTEXT` trên Google Drive chỉ được triển khai **sau khi qua Mốc Review #1 và có phê duyệt của PO**.

---

## 1. Mục tiêu & Phần cứng mục tiêu PoC

- **Phần cứng thật & Nền tảng quản trị mục tiêu:** **HPE Networking Instant On Access Point AP22** (`vendor_code`: `hpe_instant_on`), quản lý tập trung qua **HPE Instant On Cloud Portal**.
  - Yêu cầu Gate nghiệm thu phần cứng: Đạt **`3/3` hệ điều hành (`iOS`, `Android`, `Windows`)** trên **Instant On AP22 thật**, hoàn tất kịch bản đa dự án, Fail-Closed, cô lập mạng nội bộ và đối chiếu log.
- **Adapter phát triển/kiểm thử nội bộ:** **`mock`** — chỉ phục vụ phát triển giao diện, kiểm thử hồi quy state machine và kiểm tra bảo mật bằng `pytest` ở local/CI; **không tính** vào Gate nghiệm thu phần cứng.

---

## 2. Kiến trúc & Nguyên tắc bảo mật cốt lõi

- **Topology & Stack dự kiến (Linux VM):**
  - **Nginx (`HTTPS 443`):** Reverse proxy kết thúc TLS, chuyển tiếp `X-Forwarded-For` và `X-Request-ID`.
  - **FastAPI Portal:** Tầng điều khiển lõi tích hợp qua giao diện `VendorAdapter` chuẩn hóa (**tuyệt đối không có `if vendor == ...` trong FastAPI**).
  - **PostgreSQL (Docker Private Network):** Không publish port ra ngoài host VM; lưu 4 bảng cốt lõi (`projects`, `deployment_sites`, `portal_sessions`, `audit_events`).
  - **FreeRADIUS (tùy chọn `--profile radius`):** Lắng nghe `UDP 1812` (Auth) và `UDP 1813` (Accounting `Start`/`Stop`), tách biệt hoàn toàn khỏi Guest VLAN và chỉ mở cho mạng quản trị AP22/lab khi cấu hình RADIUS được xác minh & PO duyệt.
- **Multi-tenant phía máy chủ:** Resolve `(project_id, site_id)` từ bảng `deployment_sites` cho 2 cấu hình dự án mẫu giả lập (`proj-demo-a` / `site-a-lab-01`, `proj-demo-b` / `site-b-lab-02`); không tin tham số định danh do trình duyệt gửi.
- **Chống Open Redirect:** Đích cấp quyền bắt buộc dùng scheme `https` và thuộc danh sách trắng `allowed_grant_hosts` của từng site.
- **State Machine & Chống Replay nguyên tử:** Vòng đời `session_token` dùng một lần (`INIT` -> `CONSENTED` / `DECLINED` / `EXPIRED` / `ERROR`, và `GRANT_INITIATED`) được cập nhật nguyên tử trong PostgreSQL bằng `UPDATE ... WHERE status = 'INIT' AND expires_at > NOW()`.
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

---

## 4. Lộ trình khởi tạo mã nguồn & Kiểm thử (Sau Review #1 / PO Approval)

Sau khi PO phê duyệt bộ đặc tả tại **Review #1**, cấu trúc dự kiến sẽ được dựng gồm:

- `app/` — FastAPI core, PostgreSQL repository/migrations, `VendorAdapter` (`hpe_instant_on`, `mock`)
- `tests/` — Bộ kiểm thử tự động `pytest` (state machine nguyên tử, Open Redirect/Fail-Closed, `mock` adapter)
- `nginx/` — Cấu hình Nginx TLS reverse proxy (`HTTPS 443`)
- `docker-compose.yml` — Khởi chạy `nginx`, `fastapi-portal`, `postgres` (private network) và profile tùy chọn `--profile radius`

Các lệnh kiểm chứng tiêu chuẩn trên Ubuntu Lab VM (sau khi dựng mã nguồn):

```bash
# Kiểm tra đồng bộ đồng hồ UTC cho đối chiếu log (±5s)
timedatectl status   # Kỳ vọng: Time zone: Etc/UTC, NTP service: active, System clock synchronized: yes

# Chạy unit/integration test tự động (state machine, Fail-Closed, Open Redirect, mock adapter)
pytest

# Dựng và dừng stack dịch vụ PoC
docker compose up -d
docker compose down
```

---

## 5. Quy tắc bảo mật & Quản trị tài liệu

- **Tuyệt đối không commit** file `.env`, secret, API key, RADIUS shared secret, token, dữ liệu PII hoặc địa chỉ MAC thật của người dùng/thiết bị cá nhân lên repository.
- Mọi ảnh chụp, log và bằng chứng đối chiếu trước khi chia sẻ phải đi qua quy trình ẩn dữ liệu (**redaction**) tại [Planning/04-test-matrix-and-acceptance.md](./Planning/04-test-matrix-and-acceptance.md).
- Không chỉnh sửa các tài liệu tham chiếu hiện có trong Google Drive `CTIN/` (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`, `Wifi Marketing solution for store_sent.pdf`, `PROJECT_CONTEXT`) khi chưa có phê duyệt chính thức của PO.
