# Kiến trúc kỹ thuật, Luồng xử lý & Mô hình dữ liệu PoC — CTIN Smart WiFi V1.0

Tài liệu này mô tả kiến trúc triển khai trên Lab VM, ranh giới trách nhiệm giữa các lớp hệ thống, sơ đồ tuần tự các tình huống chuẩn và lỗi, mô hình dữ liệu PostgreSQL mức PoC và Threat Model sơ bộ.

---

## 1. Sơ đồ kiến trúc PoC (Control Plane vs Data Plane)

Kiến trúc bám sát Slide 4 (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`), tích hợp ranh giới tách cổng `HTTPS 443` / `RADIUS 1812-1813` tham chiếu từ `Wifi Marketing solution for store_sent.pdf` (trang 21), chuẩn giao thức `RFC 2865`/`RFC 2866` (RADIUS Auth/Accounting `1812/1813`), `RFC 8908`/`RFC 8910` (Captive Portal API & DHCP Option 114 / IPv6 RA Option 37), sơ đồ 4 thành phần 13 bước (`CTIN/Reports/CTIN_AP22_4_Component_Flow.png`, `CTIN/Docs for Research/CTIN_SmartWiFi_Network_Fundamentals_and_AP22_Flow.md`) và rà soát khung kỹ thuật ngày 09/12/2026 tại `CTIN/Reports/Report_09.12.26.S.md`. Nhánh `FreeRADIUS` được đặt dưới dạng Docker Compose profile tùy chọn (`--profile radius`) để kích hoạt cho **HPE Networking Instant On Access Point AP22** sau khi xác minh thực tế phương thức AAA trên lab (chỉ tham vấn **Cố vấn Network — Anh Nam** khi cần xác nhận đặc thù hạ tầng mạng không thể tự quyết) và được **Chủ dự án / Reviewer tổng (PO) phê duyệt**.

```mermaid
flowchart TD
    subgraph LAB["GUEST WI-FI LAB"]
        G["Guest Clients (iOS / Android / Windows)"]
        AP["HPE Networking Instant On AP22"]
        G --- AP
    end

    FW["Firewall / Guest VLAN (Pre-auth Walled Garden & Isolation)"]
    NET["Internet (Post-auth Only)"]
    ADMIN["Lab Management / AAA Network"]

    AP --- FW
    FW -->|"Cho phep sau cap quyen"| NET
    FW -->|"HTTPS 443"| NGX

    subgraph VM["CTIN SMART WIFI - LAB VM (Docker Compose)"]
        NGX["Nginx (HTTPS 443 Reverse Proxy)"]
        PORTAL["FastAPI Portal (Core + hpe_instant_on / mock)"]
        DB["PostgreSQL (Docker Private Network)"]
        RAD["FreeRADIUS (Optional --profile radius)"]
        NGX --> PORTAL
        PORTAL --- DB
        RAD -.->|"Dong bo trang thai phien"| DB
    end

    AP -.->|"UDP 1812 Auth / 1813 Acct (neu bat RADIUS)"| ADMIN
    ADMIN -.->|"Chi mo cho AP22 / mang quan tri, chan Guest VLAN"| RAD
```

### Quy tắc cách ly mạng bắt buộc
- **Guest VLAN:** Trước khi cấp quyền, khách chỉ được phép DNS, DHCP (hỗ trợ `RFC 8910` Option 114 / IPv6 RA Option 37 cho `RFC 8908` Captive Portal API nếu hạ tầng lab bật) và `HTTPS 443` tới `Nginx` (cùng các domain tối thiểu trong `Allowed Domains` / walled garden bắt buộc của **AP22** nếu có). **Cấm tuyệt đối** Guest VLAN truy cập vào dải mạng nội bộ CTIN, SSH VM, PostgreSQL port, hoặc cổng RADIUS `1812/1813`.
- **Docker Private Network & Edge Isolation:** Đã hợp nhất lên `main` (`620bee8`, baseline `v0.1.0-poc` — Review #1 PO Approved ngày 15/12/2026), `docker-compose.yml` tách 2 mạng Docker (`edge_net` cho `nginx:1.27-alpine` <-> `fastapi-portal` và `internal_db_net` với `internal: true` cho `postgres:16-alpine`), không publish port PostgreSQL ra host VM, mount `:ro` `001_schema.sql` & `002_seed_demo.sql` vào `/docker-entrypoint-initdb.d/` và gắn healthcheck `/healthz` cho `fastapi-portal`. Cấu hình Nginx (`TLS 1.2/1.3`) đặt `proxy_redirect off`, `proxy_intercept_errors on` -> `503` (kèm `X-Request-ID` và `Cache-Control: no-store` Fail-Closed). Trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** *(chờ E2E lab & Review #2 / PO duyệt trước khi merge `main`)*, Compose bổ sung mount `:ro` `003_radius_accounting.sql` (`radacct`, `radpostauth` lưu `[REDACTED]`) & `004_seed_ap22_lab.sql`, cùng container `freeradius` (`--profile radius`, bind `${RADIUS_BIND_IP:-127.0.0.1}:1812/1813/udp`, nối `edge_net` + `internal_db_net`).
- **Tách riêng kênh AAA:** Khi bật `FreeRADIUS` (`--profile radius`), cổng UDP `1812` (Authentication, `RFC 2865`) và `1813` (Accounting `Start`/`Interim-Update`/`Stop`, `RFC 2866`) chỉ nhận kết nối từ IP/subnet của **AP22** hoặc mạng quản trị lab, tuyệt đối không mở tới Guest VLAN.

---

## 2. Ranh giới trách nhiệm giữa các thành phần

| Thành phần | Thuộc lớp | Trách nhiệm BẮT BUỘC làm | Việc KHÔNG làm |
| :--- | :---: | :--- | :--- |
| **AP22 + Firewall** | Data Plane | Giữ trạng thái chặn mặc định (pre-auth), chặn mạng nội bộ; redirect khách sang Portal; **mở cửa Internet** khi nhận xác nhận hợp lệ theo cơ chế AAA/External Captive Portal đã được Chủ dự án / Reviewer tổng duyệt; **tự động ngắt quyền** khi hết thời lượng phiên mạng; xuất log thiết bị để đối chiếu. **Phải tắt Fail-Open/Bypass.** | Không lưu business logic theo dự án thuê, không quyết định giao diện trang chào. |
| **Nginx Reverse Proxy** | Edge / TLS | Kết thúc TLS (`HTTPS 443`), chuyển tiếp header chuẩn (`X-Forwarded-For`, `X-Request-ID`) vào FastAPI, ẩn chi tiết nội bộ backend. | Không chứa nghiệp vụ dự án, không tự redirect bỏ qua kiểm tra của FastAPI. |
| **FastAPI Portal (Core)** | Control Plane | **Resolve ngữ cảnh dự án/điểm triển khai từ DB**; kiểm tra hợp lệ và tạo `portal_sessions` (opaque `session_token` có TTL); render trang chào đúng dự án; ghi nhận **Đồng ý / Từ chối / Lỗi** vào PostgreSQL; gọi `VendorAdapter` (không rẽ nhánh `if vendor == ...`); cung cấp log JSON chuẩn UTC để đối chiếu. | Không trực tiếp định tuyến hay chặn/mở gói tin mạng của khách; không tự kết luận khách đã ra được Internet chỉ từ thao tác bấm nút. |
| **Vendor Adapter** | Integration | Chuyển đổi tham số đặc thù từng adapter (`hpe_instant_on` cho **HPE Networking Instant On AP22** và `mock` chỉ phục vụ dev/test nội bộ) sang chuẩn `EntryContext`; kiểm tra whitelist đích cấp quyền; tạo hành động cấp quyền (`HTTP_REDIRECT` / `HTML_FORM_POST` / `RADIUS_AUTH`). | Không truy cập bừa domain ngoài whitelist; không rẽ nhánh logic vào tầng nghiệp vụ lõi của Portal. |
| **PostgreSQL** | Data Store | Lưu cấu hình 2 dự án mẫu, bảng ánh xạ thiết bị -> dự án/site, vòng đời `portal_sessions` và `audit_events` bất biến để đối chiếu log. | Không expose trực tiếp ra mạng ngoài VM. |

---

## 3. Luồng xử lý Captive Portal & Fail-Closed

```mermaid
sequenceDiagram
    autonumber
    participant C as "Guest Client"
    participant AP as "Instant On AP22 / Firewall"
    participant P as "Nginx + FastAPI Portal"
    participant AD as "Vendor Adapter"
    participant DB as "PostgreSQL"

    C->>AP: Ket noi SSID khach, nhan IP
    Note over AP: Pre-auth ACL: Chan Internet & Mang noi bo
    C->>AP: Gui HTTP probe / mo trinh duyet
    AP-->>C: Redirect kem tham so thiet bi toi Portal (HTTPS 443)

    C->>P: GET /portal (tham so tu AP)
    P->>AD: parse_entry_request(params)
    P->>DB: Tra bang deployment_sites + whitelist grant host

    alt Tham so sai / Khong khop bang cau hinh / Loi DB
        P->>DB: Ghi audit_events (ERROR) neu DB san sang
        P-->>C: Trang thong bao loi an toan (Fail-Closed, khong redirect)
        Note over AP: Giu nguyen chan Internet
    else Hop le (da resolve project_id, site_id)
        P->>AD: validate_grant_target(...)
        P->>DB: Tao portal_sessions (INIT, TTL ngan) + audit IMPRESSION
        P-->>C: Hien thi trang chao dung Du an & Diem trien khai
    end

    alt Khach chon Tu choi (Decline)
        C->>P: POST /portal/decision (session_token, decline)
        P->>DB: Cap nhat DECLINED + audit DECLINE
        P-->>C: Thong bao da ghi nhan tu choi, huong dan thu lai
        Note over AP: Tiep tuc giu chan Internet
    else Phien het han TTL / Replay session da dung
        C->>P: POST /portal/decision (session_token het han hoac da dung)
        P->>DB: Cap nhat EXPIRED + audit EXPIRED
        P-->>C: Thong bao phien het han, yeu cau ket noi lai
        Note over AP: Giu chan Internet
    else Khach chon Dong y (Consent) va phien hop le
        C->>P: POST /portal/decision (session_token, consent)
        P->>DB: Kiem tra phien INIT & chua het han -> CONSENTED + audit CONSENT
        P->>AD: build_grant_action(session, config)
        P->>DB: Cap nhat GRANT_INITIATED + audit GRANT_INITIATED
        P-->>C: Tra hanh dong cap quyen (Redirect/Form/RADIUS da whitelist)
        C->>AP: Gui yeu cau cap quyen toi AP22 / Gateway
        Note over AP: Xac minh hop le (hoac RADIUS Access-Accept) -> Mo cua Internet
    end
```

### Nguyên tắc bảo mật cốt lõi trong luồng xử lý
1. **Không dùng "ẩn tham số" để chống giả mạo:** Mọi tham số đi qua trình duyệt khách đều có thể bị xem và sửa đổi. Do đó:
   - Ngữ cảnh `(project_id, site_id, vendor)` **phải được resolve phía server** từ bảng ánh xạ `deployment_sites` trong PostgreSQL dựa trên định danh AP/SSID/entry point đã đăng ký trước.
   - Đích cấp quyền (như URL đích cấp quyền/xác thực của **HPE Networking Instant On AP22** hoặc adapter đã đăng ký) **phải vượt qua whitelist host/scheme** (`https` + `allowed_grant_hosts`) trong cấu hình để chống lỗ hổng **Open Redirect** (kiểm tra ở cả `VendorAdapter.validate_grant_target()` và cơ chế defense-in-depth trong `PortalService` trước khi trả `GrantAction`).
   - Ngay ở lần tải trang đầu tiên (`GET /portal`), server lưu toàn bộ ngữ cảnh đã xác thực vào PostgreSQL dưới một **`session_token` ngẫu nhiên** (opaque token, chỉ dùng 1 lần, login TTL ngắn ví dụ 5 phút; mọi phản hồi trang chào/lỗi đều đặt `Cache-Control: no-store`). Khi khách bấm nút, client chỉ gửi lại `session_token`, còn FastAPI đọc toàn bộ ngữ cảnh từ DB và thực thi cập nhật nguyên tử `UPDATE portal_sessions SET status = ..., decided_at = NOW() WHERE session_token = ... AND status = 'INIT' AND expires_at > NOW()` (kể cả chuyển `INIT -> EXPIRED` cũng dùng đồng hồ DB trên PostgreSQL — đã hiện thực tại `app/db/state_machine.py` và `PortalRepository` trên `main` tag `v0.1.0-poc` sau Review #1 Approved 15/12/2026).
2. **Xác nhận mở mạng thực tế:** FastAPI ghi `GRANT_INITIATED` khi phát lệnh/hành động cấp quyền cho khách, nhưng chỉ khẳng định cấp quyền thành công sau khi đối chiếu với log thiết bị mạng (HPE Instant On Cloud Portal / AP22) hoặc bản tin **RADIUS Accounting `Start`** (`Acct-Session-Id`, `RFC 2866`).
3. **Xử lý hết hạn phiên mạng (Network Session Expiry):** Khi hết thời gian sử dụng Internet đã cấp (ví dụ 15–30 phút trong lab), **AP22** chủ động thu hồi quyền và đưa khách về trạng thái pre-auth (chặn Internet, buộc mở lại trang chào cho phiên mới; kèm bản tin **RADIUS Accounting `Interim-Update` (nếu bật) và `Stop`** theo `RFC 2866` nếu bật RADIUS).

---

## 4. Mô hình dữ liệu PostgreSQL mức PoC (lót đường MVP)

Schema PoC gồm **4 bảng cốt lõi**, vừa gọn cho PoC vừa chuẩn hóa event model để lên MVP tính ngay được `Impression`, `Click (Consent)`, `CTR`, thống kê theo điểm phát (`Venue`) và theo giờ.

> **Trạng thái DDL & Repository (cập nhật 15/12/2026):** Toàn bộ DDL PostgreSQL 16+ (`app/db/sql/001_schema.sql`), bộ seed `mock` cố định (`002_seed_demo.sql`), lớp `PortalRepository` (`app/db/repositories.py`), `app/db/state_machine.py` và ORM `app/db/models.py` đã hợp nhất lên **`main` (`620bee8`, baseline `v0.1.0-poc`)** và pass **`114/114` `pytest`** + **`11/11` Local CA E2E** trên `ubuntu-docker-lab`. Trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** (`122/122` `pytest`), bổ sung `003_radius_accounting.sql` (`radacct`, `radpostauth`) và `004_seed_ap22_lab.sql` (chờ kiểm chứng `--profile radius` trên `ubuntu-docker-lab` & Review #2 trước khi hợp nhất `main`).

```mermaid
erDiagram
    PROJECTS ||--o{ DEPLOYMENT_SITES : "so huu"
    PROJECTS ||--o{ PORTAL_SESSIONS : "ap dung"
    DEPLOYMENT_SITES ||--o{ PORTAL_SESSIONS : "phat sinh"
    PORTAL_SESSIONS ||--o{ AUDIT_EVENTS : "ghi nhan"

    PROJECTS {
        uuid id PK
        varchar code UK
        varchar name
        varchar portal_title
        text terms_text
        varchar brand_color
        boolean is_active
        timestamptz created_at
    }

    DEPLOYMENT_SITES {
        uuid id PK
        uuid project_id FK
        varchar site_code UK
        varchar site_name
        varchar vendor
        varchar ap_identifier
        varchar ssid_name
        jsonb allowed_grant_hosts
        integer login_ttl_seconds
        boolean is_active
        timestamptz created_at
    }

    PORTAL_SESSIONS {
        uuid id PK
        varchar session_token UK
        uuid project_id FK
        uuid site_id FK
        varchar vendor
        varchar status
        varchar client_mac_hash
        varchar ap_mac
        varchar os_family
        text validated_grant_url
        jsonb entry_metadata_json
        timestamptz expires_at
        timestamptz decided_at
        timestamptz created_at
    }

    AUDIT_EVENTS {
        bigserial id PK
        uuid session_id FK
        uuid project_id FK
        uuid site_id FK
        varchar vendor
        varchar event_type
        varchar ap_mac
        varchar client_mac_hash
        varchar os_family
        varchar correlation_key
        jsonb metadata_json
        timestamptz timestamp_utc
    }
```

### Quy ước trạng thái, ràng buộc DDL & loại sự kiện chuẩn
- **Ràng buộc DDL PostgreSQL 16+ (`001_schema.sql`):** Thiết lập `SET TIME ZONE 'UTC'`, dùng `TIMESTAMPTZ` & `JSONB`; các ràng buộc `CHECK` gồm `portal_sessions.status` (6 giá trị), `audit_events.event_type` (7 giá trị), `login_ttl_seconds > 0`, `jsonb_typeof(allowed_grant_hosts) = 'array'`, khóa duy nhất `uq_deployment_sites_vendor_ap UNIQUE (vendor, ap_identifier)`, và 6 index (gồm `idx_portal_sessions_status_expires` và `idx_audit_events_analytics_ctr (project_id, site_id, event_type, timestamp_utc)` phục vụ thống kê CTR/Venue theo giờ ở MVP). Trường `entry_metadata_json` chỉ lưu metadata kỹ thuật không chứa PII/MAC thô hay secret.
- **Trạng thái `portal_sessions.status`:**
  - `INIT`: Phiên vừa được tạo sau khi resolve ngữ cảnh & kiểm tra whitelist thành công.
  - `CONSENTED`: Khách đã bấm Đồng ý hợp lệ (chuyển tiếp ngay sang bước sinh hành động cấp quyền).
  - `DECLINED`: Khách bấm Từ chối (terminal state — muốn kết nối lại phải khởi tạo phiên mới).
  - `GRANT_INITIATED`: Portal đã trả hành động cấp quyền (redirect/form/RADIUS) để hoàn tất với thiết bị mạng (terminal state cho token đăng nhập, chống replay).
  - `EXPIRED`: Khách gửi quyết định sau thời điểm `expires_at`.
  - `ERROR`: Lỗi kiểm tra ngữ cảnh, sai whitelist, hoặc lỗi adapter/AAA.
- **Loại sự kiện `audit_events.event_type`:**
  - `IMPRESSION`: Trang chào được tạo và trả thành công cho thiết bị khách.
  - `CLICK`: Đã đăng ký sẵn trong `CHECK` constraint và `idx_audit_events_analytics_ctr` để lên MVP đo phễu `IMPRESSION -> CLICK -> CONSENT` / `CTR` không cần migrate phá vỡ schema (trong PoC, thao tác đồng ý ghi `CONSENT`).
  - `CONSENT`: Khách bấm Đồng ý hợp lệ (tương ứng chỉ số *Click* trong báo cáo WiFi Marketing PoC).
  - `DECLINE`: Khách bấm Từ chối.
  - `GRANT_INITIATED`: Đã phát hành động cấp quyền sang AP/AAA (kèm `correlation_key` để ghép log thiết bị).
  - `EXPIRED`: Phiên đăng nhập hết hạn khi thao tác.
  - `ERROR`: Phát sinh lỗi đầu vào, vi phạm whitelist, hoặc lỗi hệ thống.

### Dữ liệu mẫu 2 dự án giả lập (Seed Data mức PoC)
Toàn bộ thông tin dưới đây là **dữ liệu giả lập** phục vụ kiểm thử rẽ nhánh theo dự án và điểm triển khai:

| `project.code` | Tên dự án giả lập | `site.site_code` | Điểm triển khai giả lập | Tiêu đề trang chào kiểm thử |
| :--- | :--- | :--- | :--- | :--- |
| `proj-demo-a` | Dự án Demo A (Mô hình Cửa hàng) | `site-a-lab-01` | Điểm lab A — Khu vực Quầy mẫu 01 | `Chào mừng đến Dự án Demo A — Free Guest WiFi` |
| `proj-demo-b` | Dự án Demo B (Mô hình Sảnh sự kiện) | `site-b-lab-02` | Điểm lab B — Khu vực Sảnh mẫu 02 | `Chào mừng đến Dự án Demo B — Sự kiện khách mời` |

> **Quy ước trường `vendor` & Seed PoC (`002_seed_demo.sql` vs. `004_seed_ap22_lab.sql`):** Trường `vendor` chỉ nhận `hpe_instant_on` (kiểm thử phần cứng thật **HPE Networking Instant On Access Point AP22**) hoặc `mock` (chỉ phục vụ phát triển/kiểm thử cục bộ). Script `002_seed_demo.sql` chỉ nạp idempotent (`ON CONFLICT DO NOTHING`) cho `proj-demo-a` (`site-a-lab-01`, `mock-ap-01`) và `proj-demo-b` (`site-b-lab-02`, `mock-ap-02`) với `vendor = 'mock'`, `allowed_grant_hosts = ["mock-ap.local"]`, `login_ttl_seconds = 300`, **không seed** `hpe_instant_on`. Sau khi đo `T08` trên AP22 `3.4.2.0` và PO duyệt Nhánh A (`T09`), nhánh `feat/ap22-branch-a-adapter-and-radius` bổ sung `004_seed_ap22_lab.sql` nạp 3 site `hpe_instant_on` (`site-a-ap22-lab`, `site-b-ap22-lab`, `site-guest-lab-ap22`, `ap_identifier = "CTIN-SmartWiFi-Lab::<SSID>"`, `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]`).

---

## 5. Threat Model sơ bộ mức PoC & Định hướng tiến hóa MVP

### Bảng Threat Model mức PoC

| Mối đe dọa | Kịch bản tấn công / Lỗi | Biện pháp kiểm soát trong PoC |
| :--- | :--- | :--- |
| **URL Tampering (Sửa tham số dự án/AP)** | Khách sửa query param để giả mạo dự án khác hoặc đánh lừa parser. | Resolve `(project_id, site_id)` từ bảng `deployment_sites` phía server; không cho phép tham số URL tự ghi đè `project_id`. |
| **Open Redirect** | Kẻ tấn công thay tham số đích cấp quyền (grant URL) bằng domain lừa đảo bên thứ ba để lừa trình duyệt chuyển hướng. | Kiểm tra scheme (`https`) và đối chiếu hostname với `allowed_grant_hosts` của từng site/adapter; từ chối (`400`/`403`) nếu sai lệch. |
| **Session Replay / Race Condition** | Dùng lại một `session_token` đã bấm Đồng ý nhiều lần hoặc bấm sau khi hết hạn. | Cập nhật trạng thái nguyên tử (`UPDATE ... WHERE status = 'INIT' AND expires_at > NOW()`) trong PostgreSQL; token chỉ dùng 1 lần. |
| **Bypass Walled Garden / Xâm nhập mạng nội bộ** | Khách truy cập trực tiếp IP nội bộ CTIN, PostgreSQL, cổng RADIUS `1812/1813`, hoặc cổng quản trị VM từ SSID khách. | Firewall / Guest VLAN cô lập hoàn toàn dải mạng nội bộ; PostgreSQL chỉ chạy trên Docker private network; FreeRADIUS (nếu bật) chặn hoàn toàn từ Guest VLAN; chỉ mở `HTTPS 443` tới Nginx. |
| **Portal / DB / RADIUS Downtime gây Fail-Open** | Container FastAPI, PostgreSQL hoặc FreeRADIUS bị dừng/treo khiến AP tự cho khách ra Internet không qua trang chào. | Tắt mọi cấu hình fail-open/bypass trên **AP22**; trả `503` không redirect khi lỗi nội bộ; kiểm chứng test case dừng container vẫn giữ chặn Internet 100%. |
| **Lộ Secret hoặc PII trong bằng chứng bàn giao** | Log hoặc file cấu hình chụp trong hồ sơ review/bàn giao cho Chủ dự án / Reviewer tổng còn sót RADIUS secret, API key, hoặc MAC/IP thật. | Tách secret ra `.env` (không commit); băm MAC bằng HMAC-SHA256 (`hash_client_mac()`), xuất `client_mac_hash`/`ap_mac` trong structured JSON log UTC và tự động che trường nhạy cảm qua `sanitize_log_extra()`; validator Fail-Closed (`app/config.py` + `app/main.py`) từ chối khởi động nếu `MAC_HASH_SECRET` còn trống, giá trị mặc định hoặc `CHANGE_ME_*` ngoài môi trường `development` (đã hợp nhất lên `main` tại `v0.1.0-poc` / `620bee8`, kèm `scripts/reconcile_and_redact_logs.py` tự động hóa redaction 5 bước trên nhánh `feat/ap22-branch-a-adapter-and-radius`). |

### Định hướng tiến hóa từ PoC lên MVP (từ tham chiếu IWIFI PRO & `WMP_SRS_v1.0`)
1. **Tiến hóa 5 module:** Lõi `FastAPI Portal` của PoC chính là hạt nhân cho module **Delivery**; schema `audit_events` lót đường cho module **Analytics**; nhánh `--profile radius` mở rộng thành cụm **RADIUS** riêng khi cần quản trị băng thông/gói cước; sau đó mới bổ sung **CMS** (Portal Builder/duyệt chiến dịch) và **NMS** (giám sát cụm AP).
2. **Ánh xạ thuật ngữ dữ liệu PoC $\leftrightarrow$ `WMP_SRS_v1.0` (15 module, baseline định hướng MVP):** Để thống nhất đối chiếu giữa đặc tả PoC và bộ `WMP_SRS_v1.0` (`WMP_SRS_v1.0_Structure_and_Summary.md`), các thực thể PoC ánh xạ tương ứng như sau: `projects` + `deployment_sites` $\leftrightarrow$ `Tenant` (`TEN`), `Location` (`LOC`), `AccessPoint`/`SSIDMapping` (`AP`); `portal_sessions` $\leftrightarrow$ rút gọn của `PortalAttempt` (`PORT`) + `Session` (`SES`); `audit_events` $\leftrightarrow$ rút gọn của `PortalEvent` (`PORT`) + `AnalyticsEvent` (`STAT`).
3. **Cảnh báo kỹ thuật về MAC Randomization:** iOS và Android hiện đại tự động đổi địa chỉ MAC ngẫu nhiên theo SSID/thời gian. Do đó trong PoC chỉ dùng MAC làm khóa đối chiếu phiên tức thời với log AP/RADIUS; khi lên MVP cần tính chỉ số *New vs Return customer* bắt buộc phải định danh bằng **OTP, Zalo OA hoặc token trình duyệt**, không dựa thuần túy vào MAC (đồng thuận với `NFR-19`, `AUTH-BR-08`, `LEAD-BR-04` trong `WMP_SRS_v1.0`).
4. **Tuân thủ dữ liệu cá nhân (PII):** PoC không thu thập họ tên/SĐT thật. Khi chuyển sang giai đoạn MVP có thu thập SĐT/Zalo/Email, cần bổ sung mã hóa cột nhạy cảm, cơ chế xin đồng ý thu thập dữ liệu (`ConsentDocumentVersion` / `ConsentEvidence` tách mục đích truy cập và marketing theo `LEAD-FR-01/02`) và phân quyền xem/export dữ liệu (`pii.view`/`pii.export`).
