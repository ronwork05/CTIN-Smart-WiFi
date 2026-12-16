# Chỉ mục & Tóm tắt chi tiết bộ tài liệu `WMP_SRS_v1.0` (WiFi Marketing Platform)

> **Ngữ cảnh lập tài liệu:** Tài liệu này lập chỉ mục và tóm tắt chi tiết toàn bộ bộ đặc tả yêu cầu phần mềm (**WMP SRS v1.0** — *Ban Chuyển Đổi Số*) trong thư mục Google Drive `CTIN/README/WMP_SRS_v1.0`, phục vụ công tác rà soát baseline và đối chiếu phạm vi với dự án **CTIN Smart WiFi V1.0 (PoC)**.
>
> **Trạng thái nguồn tài liệu (ghi nhận trung thực):**
> - Toàn bộ **16/16 tệp `.xlsx`** đều mở và đọc được đầy đủ (không có tệp khóa quyền đọc, không lỗi định dạng, không có sheet ẩn, không có hình ảnh/biểu đồ/comment nhúng ngoài dữ liệu bảng).
> - Toàn bộ 16 tệp đều đang ở phiên bản **`1.0`**, ngày **`08/12/2026`**, tác giả **`BA`**, trạng thái **`Initial version – Draft for review`**, người review (**Reviewer**) đều đang ghi **`TBD`**, và cột **`Confirm`** trong sheet `4. Actors` của tất cả 15 tài liệu mức tính năng (`FL_SRS`) đều đang ghi **`TBD`**.
> - Các tệp gốc trong `CTIN/README/WMP_SRS_v1.0` được giữ nguyên vẹn tuyệt đối (chỉ đọc).

---

## 1. Tổng quan thư mục `CTIN/README/WMP_SRS_v1.0`

### 1.1. Cây cấu trúc thư mục đầy đủ

Thư mục `WMP_SRS_v1.0` có cấu trúc **phẳng (flat directory)** — **không có thư mục con**, chứa tổng cộng **16 tệp Microsoft Excel (`.xlsx`)** với **143 worksheet** và **3.707 dòng có dữ liệu** (`non-empty rows`), gồm **1 tài liệu mức hệ thống (`SL_SRS`)** và **15 tài liệu mức tính năng (`FL_SRS`)**.

```text
CTIN/README/WMP_SRS_v1.0/  (16 files, 0 subdirectories)
├── 20261208-FL_SRS-ADP-v1.0.xlsx    (37,040 B | 9 sheets)  # Adapter Management & SDK (ADP)
├── 20261208-FL_SRS-AP-v1.0.xlsx     (36,984 B | 9 sheets)  # Access Point Management (AP)
├── 20261208-FL_SRS-AUTH-v1.0.xlsx   (38,614 B | 9 sheets)  # Guest Authentication (AUTH)
├── 20261208-FL_SRS-CAM-v1.0.xlsx    (38,153 B | 9 sheets)  # Campaign Management (CAM)
├── 20261208-FL_SRS-CAT-v1.0.xlsx    (34,863 B | 9 sheets)  # Vendor & Catalog Management (CAT)
├── 20261208-FL_SRS-LEAD-v1.0.xlsx   (40,346 B | 9 sheets)  # Lead Management (LEAD)
├── 20261208-FL_SRS-LOC-v1.0.xlsx    (35,154 B | 9 sheets)  # Location Management (LOC)
├── 20261208-FL_SRS-PAG-v1.0.xlsx    (37,894 B | 9 sheets)  # Page Builder (PAG)
├── 20261208-FL_SRS-POL-v1.0.xlsx    (36,513 B | 9 sheets)  # Access Policy Management (POL)
├── 20261208-FL_SRS-PORT-v1.0.xlsx   (36,128 B | 9 sheets)  # Captive Portal (PORT)
├── 20261208-FL_SRS-PRV-v1.0.xlsx    (38,176 B | 9 sheets)  # Device Provisioning (PRV)
├── 20261208-FL_SRS-RBAC-v1.0.xlsx   (38,017 B | 9 sheets)  # User & Access Management (RBAC)
├── 20261208-FL_SRS-SES-v1.0.xlsx    (37,804 B | 9 sheets)  # Session Management (SES)
├── 20261208-FL_SRS-STAT-v1.0.xlsx   (38,632 B | 9 sheets)  # Analytics & Reporting (STAT)
├── 20261208-FL_SRS-TEN-v1.0.xlsx    (36,313 B | 9 sheets)  # Tenant Management (TEN)
└── 20261208-SL_SRS-WMP-v1.0.xlsx    (36,567 B | 8 sheets)  # System Software Requirements Specification (WMP)
```

### 1.2. Bảng danh mục toàn bộ các file (sắp xếp theo kiến trúc `SL_SRS` Sheet 5)

| STT | Đường dẫn / Tên file | Định dạng | Kích thước & Số sheet | Mã / Chủ đề & Vai trò chính |
| :---: | :--- | :---: | :--- | :--- |
| 1 | `WMP_SRS_v1.0/20261208-SL_SRS-WMP-v1.0.xlsx` | `.xlsx` | 36.567 B · 8 sheets | **WMP (System Level):** Đặc tả mức hệ thống — phạm vi sản phẩm, kiến trúc ngữ cảnh, hợp đồng liên module, 15 feature, ma trận Actor/Access, giao tiếp ngoài và 22 NFR (`NFR-01`..`NFR-22`). |
| 2 | `WMP_SRS_v1.0/20261208-FL_SRS-TEN-v1.0.xlsx` | `.xlsx` | 36.313 B · 9 sheets | **TEN — Quản lý Tenant:** Cô lập đa tenant, branding, quota tài nguyên, domain portal, retention và vòng đời `Draft/Active/Suspended/Archived`. |
| 3 | `WMP_SRS_v1.0/20261208-FL_SRS-RBAC-v1.0.xlsx` | `.xlsx` | 38.017 B · 9 sheets | **RBAC — Quản lý người dùng & phân quyền:** Danh tính quản trị, lời mời 1 lần, membership, role, phạm vi cây Location, chuyển tenant, thu hồi quyền tức thời và Audit Log bất biến. |
| 4 | `WMP_SRS_v1.0/20261208-FL_SRS-LOC-v1.0.xlsx` | `.xlsx` | 35.154 B · 9 sheets | **LOC — Quản lý địa điểm:** Cây địa điểm (`Site -> Building -> Floor -> Zone`), di chuyển node, sơ đồ tầng (Floor Plan), ghim tọa độ AP (`X/Y`) và snapshot lịch sử. |
| 5 | `WMP_SRS_v1.0/20261208-FL_SRS-CAT-v1.0.xlsx` | `.xlsx` | 34.863 B · 9 sheets | **CAT — Quản lý Vendor & Catalog:** Chuẩn hóa hãng, model (`AP/Controller/Gateway`), tương thích firmware và ma trận capability có bằng chứng (`Supported/Unsupported/Unknown`). |
| 6 | `WMP_SRS_v1.0/20261208-FL_SRS-AP-v1.0.xlsx` | `.xlsx` | 36.984 B · 9 sheets | **AP — Quản lý Access Point:** Inventory AP, nhóm AP, ánh xạ SSID (`ExternalSSIDId`), binding Adapter release, import CSV idempotent, health (`Online/Offline/Unknown/Stale`) và retire. |
| 7 | `WMP_SRS_v1.0/20261208-FL_SRS-ADP-v1.0.xlsx` | `.xlsx` | 37.040 B · 9 sheets | **ADP — Quản lý Adapter & SDK:** Hợp đồng SDK chuẩn 12 hàm, vòng đời Adapter release, capability manifest, taxonomy lỗi, chuẩn hóa event, cô lập context/secret và nâng cấp/rollback. |
| 8 | `WMP_SRS_v1.0/20261208-FL_SRS-PRV-v1.0.xlsx` | `.xlsx` | 38.176 B · 9 sheets | **PRV — Provisioning & đồng bộ thiết bị:** Connection profile, validate kết nối, discovery thiết bị, lập kế hoạch & chạy job provisioning bất đồng bộ, readback, phát hiện drift, rollback & xoay vòng secret. |
| 9 | `WMP_SRS_v1.0/20261208-FL_SRS-PAG-v1.0.xlsx` | `.xlsx` | 37.894 B · 9 sheets | **PAG — Thiết kế trang Marketing:** Page Builder kéo thả component, Media Library, Template Library, đồng bộ chỉnh sửa (`RowVersion`), responsive preview sandbox và publish snapshot bất biến. |
| 10 | `WMP_SRS_v1.0/20261208-FL_SRS-CAM-v1.0.xlsx` | `.xlsx` | 38.153 B · 9 sheets | **CAM — Quản lý chiến dịch Marketing:** Phân phối phiên bản Page/Policy/Auth theo target (`AllTenant/Location/Group/AP` + `SSIDFilter`), lịch lặp & DST, giải quyết xung đột deterministic và fallback Default Campaign. |
| 11 | `WMP_SRS_v1.0/20261208-FL_SRS-PORT-v1.0.xlsx` | `.xlsx` | 36.128 B · 9 sheets | **PORT — Captive Portal:** Điều phối runtime khi khách kết nối WiFi, xác thực redirect từ thiết bị, tạo `PortalAttempt` token chống replay, pin snapshot campaign, gọi `AUTH`/`POL`/`ADP`/`SES` và theo dõi `PortalEvent`. |
| 12 | `WMP_SRS_v1.0/20261208-FL_SRS-AUTH-v1.0.xlsx` | `.xlsx` | 38.614 B · 9 sheets | **AUTH — Xác thực khách truy cập:** Cấu hình versioned cho các phương thức `ClickThrough`, `Form`, `OTP` (SMS/Email), `Voucher`, Returning Guest có consent; tách biệt hoàn toàn với bước cấp quyền mạng. |
| 13 | `WMP_SRS_v1.0/20261208-FL_SRS-POL-v1.0.xlsx` | `.xlsx` | 36.513 B · 9 sheets | **POL — Quản lý chính sách truy cập:** Policy versioned (timeout, bandwidth `kbps`, quota `bytes`, concurrent limit), `WalledGarden`, `Allowlist/Blocklist` và capability gating trước khi cấp quyền. |
| 14 | `WMP_SRS_v1.0/20261208-FL_SRS-SES-v1.0.xlsx` | `.xlsx` | 37.804 B · 9 sheets | **SES — Quản lý phiên truy cập:** Vòng đời phiên mạng (`Pending/Active/Ended/Failed`), tách `ObservationState` (`Fresh/Stale/Unknown`), điều khiển `Disconnect`/`ApplyPolicy`/`Block`, đối soát và RADIUS/Accounting (`Start/Update/Stop`). |
| 15 | `WMP_SRS_v1.0/20261208-FL_SRS-LEAD-v1.0.xlsx` | `.xlsx` | 40.346 B · 9 sheets | **LEAD — Quản lý Lead & Consent:** Tài liệu điều khoản/consent versioned, thu thập bằng chứng consent append-only, lưu & loại trùng lead (không merge theo MAC), tách quyền `pii.view`/`pii.export`, rút consent, DSR và retention. |
| 16 | `WMP_SRS_v1.0/20261208-FL_SRS-STAT-v1.0.xlsx` | `.xlsx` | 38.632 B · 9 sheets | **STAT — Thống kê & báo cáo:** Event ingestion/dedupe/quarantine, định nghĩa chuẩn hóa chỉ số Access, Network, Location, Marketing (CTR/Funnel) và Lead, cơ chế `N/A`/`Coverage`/`DataAsOf` và reprocess. |

> **Quy chuẩn chung của toàn bộ 15 file `FL_SRS`:**
> - Đều gồm **9 sheet chuẩn hóa**: `1. Cover`, `2. Revision`, `3. Feature Overview`, `4. Actors`, `5. Functional Requirements`, `6. Business Rules`, `7. Business Flows`, `8. Data Definition`, `9. Wireframe`.
> - Đều có phần `II. FR to Task Mapping` trong Sheet 5 ánh xạ từng FR sang các đầu việc `API`, `UI`, `BL`, `UT`, `MT` (mức ưu tiên đều là `High`).
> - Sheet `8. Data Definition` đều kèm ghi chú chuẩn: chỉ dùng `Unique = Yes` cho khóa đơn; mọi timestamp dùng **UTC**; mọi entity `tenant-scoped` bắt buộc kiểm tra `TenantId`; mô hình dữ liệu ở mức **logical data model** (physical schema thuộc SDS).
> - Sheet `9. Wireframe` đều gồm 3 phần: *I. Màn hình danh sách (Desktop)*, *II. Form/Panel chi tiết (Desktop)* và *III. Mobile View / Responsive*, kèm quy ước Empty/Error state và phân quyền hiển thị nút.

---

## 2. Mô tả chi tiết nội dung từng file

### 2.1. `20261208-SL_SRS-WMP-v1.0.xlsx` — Đặc tả mức Hệ thống (`SL_SRS-WMP`)

#### Thông tin chung
- **Tên file:** `20261208-SL_SRS-WMP-v1.0.xlsx`
- **Doc ID / Tên tài liệu:** `SL_SRS-WMP` — *System Software Requirements Specification* (`WIFI MARKETING PLATFORM (WMP)`)
- **Phiên bản / Ngày ban hành:** `1.0` — `08/12/2026` (*Rev 1.0: Initial version – Draft for review*, Tác giả: `BA`, Đơn vị: `Ban Chuyển Đổi Số`, Reviewer: `TBD`).
- **Phạm vi áp dụng:** Tài liệu đặc tả mức hệ thống làm đầu vào cho toàn bộ 15 `FL_SRS`, tài liệu thiết kế hệ thống (`SDS`), phát triển và kiểm thử UAT.

#### Cấu trúc 8 sheet chính
1. `1. Cover` (11 dòng dữ liệu) — Thông tin định danh tài liệu.
2. `2. Revision` (3 dòng dữ liệu) — Lịch sử phiên bản.
3. `3. Product Scope` (25 dòng dữ liệu) — Overview, Problem Statement, Objectives, Business Value, Success Criteria, Stakeholders.
4. `4. System Overview` (27 dòng dữ liệu) — Purpose, In/Out of Scope, System Context, Cross-feature Contracts.
5. `5. System Features Overview` (36 dòng dữ liệu) — Danh mục 15 feature, Phase đề xuất, Task Naming Convention, Feature Dependency / Delivery Order.
6. `6. Actor & Access Model` (36 dòng dữ liệu) — Định nghĩa 10 Actor, Access Model và Ma trận phân quyền theo 15 feature.
7. `7. System Interfaces` (22 dòng dữ liệu) — Giao tiếp hệ thống ngoài, phương thức tích hợp và Integration Boundaries.
8. `8. Non-functional Requirements` (38 dòng dữ liệu) — 22 NFR (`NFR-01`..`NFR-22`) và 7 hạng mục mở `TBD-01`..`TBD-07`.

#### Tóm tắt chi tiết nội dung từng phần

1. **`3. Product Scope` — Phạm vi sản phẩm & Tiêu chí thành công:**
   - **Tổng quan & Vấn đề cần giải quyết:** WMP là nền tảng quản lý WiFi Marketing **đa tenant, đa vendor** (quản trị hạ tầng, thiết kế marketing page, phân phối campaign, xác thực khách, điều khiển phiên và khai thác lead/thống kê). Khắc phục tình trạng nội dung portal và cấu hình AP phân tán theo hãng, khó theo dõi trạng thái thực tế của thiết bị/phiên và thiếu chuẩn dữ liệu dễ lộ PII/trùng lead.
   - **Mục tiêu & Giá trị:** Cô lập tenant theo cây `Location`/RBAC; cho phép tạo page không cần code (`no-code`), publish snapshot và phân phối theo AP/SSID/lịch; tích hợp thiết bị qua SDK/Adapter kiểm tra capability và đối soát kết quả; thu thập consent, lead và event chuẩn có thể kiểm thử.
   - **Tiêu chí thành công (UAT):**
     - Tenant A không đọc/sửa được tài nguyên Tenant B qua UI hoặc API.
     - Page `Draft` không hiển thị lên production; chọn đúng revision tại AP/SSID khi có xung đột lịch/mức ưu tiên.
     - Các thao tác `provision`/`authorize`/`disconnect`/`apply policy` chỉ ghi nhận thành công khi có outcome xác nhận, tuyệt đối không báo thành công khi `Unknown`.
     - Báo cáo đối soát được với event mẫu, loại trùng và hiển thị `N/A` khi thiếu nguồn *(chỉ tiêu định lượng về tải/SLA ghi `TBD`)*.
   - **Stakeholders:** Platform Owner, BA, Developer, Tester, Operations, Tenant Admin, Network Operator, Marketing, Analyst, Guest, Vendor integration developer và đơn vị phụ trách bảo mật/dữ liệu cá nhân.

2. **`4. System Overview` — Kiến trúc ngữ cảnh & Hợp đồng liên tính năng:**
   - **Phạm vi In-Scope:** 15 module (`TEN`, `RBAC`, `LOC`, `CAT`, `AP`, `ADP`, `PRV`, `PAG`, `CAM`, `PORT`, `AUTH`, `POL`, `SES`, `LEAD`, `STAT`) xây dựng theo 5 nguyên tắc:
     1. *Tenant-centric:* mọi dữ liệu nghiệp vụ gắn `TenantId`; catalog & release ở mức platform.
     2. *Adapter-based:* mỗi AP gắn 1 Adapter release; Core không phụ thuộc Vendor.
     3. *Campaign-driven:* publish page/version riêng, campaign pin version và resolve tại runtime.
     4. *Guest journey:* `verified network redirect -> PORT attempt -> CAM resolve -> PAG render -> AUTH -> POL -> ADP authorize -> SES confirm -> LEAD/STAT event`.
     5. *Event-driven:* nguồn được xác minh, idempotency, lưu `occurredAt`/`receivedAt` và snapshot IDs.
   - **Phạm vi Out-of-Scope:** Tính phí/billing, marketplace, CRM automation, thiết kế RF, packet capture, dự báo AI, SSO chuyên biệt, quản lý cấu hình mạng ngoài capability.
   - **Tương tác & Ownership:** WMP Core giữ *desired config* và bản ghi logic; Vendor network sở hữu *observed network state*; Guest browser qua `HTTPS`; Identity/OTP provider và Secret/Asset store.
   - **Cross-feature Contracts:** Server tự resolve `TenantId` từ trusted membership/binding; ID nội bộ `UUID`; phiên bản đã publish bất biến (`immutable`); optimistic concurrency cho nháp; mọi mutation quan trọng ghi audit; tác vụ bất đồng bộ có `RequestId`/`CorrelationId`/`IdempotencyKey` và phải đối soát trạng thái `Unknown`; tách biệt *lifecycle state* và *observation state*; giờ lưu **UTC**, lịch theo **IANA timezone**; chuẩn mã lỗi API (`VALIDATION`, `UNAUTHENTICATED`, `FORBIDDEN`, `NOT_FOUND`, `CONFLICT`, `NOT_SUPPORTED`, `RATE_LIMIT`, `UNREACHABLE`, `TIMEOUT`, `VENDOR_ERROR`).

3. **`5. System Features Overview` — Lộ trình, Quy ước Task & Thứ tự phụ thuộc:**
   - **Phân pha đề xuất:** *Phase 1* – core end-to-end (phạm vi tối thiểu cho mỗi feature); *Phase 2* – capability mở rộng, OTP/voucher, versioning nâng cao, floor plan, analytics nâng cao; *Phase 3* – commercial ngoài scope hiện tại *(thứ tự chi tiết `TBD` sau lab vendor)*.
   - **Quy ước đặt tên:** `<CODE>-FR-<NN>`, `<CODE>-BR-<NN>`, `<CODE>-FL-<NN>` (ví dụ trong sheet ghi `CAM-FR-01`, `CAM-BR-01`, `CAM-FL-01`); Task Name `<CODE>-<TYPE>-<NNN>: <Title>` với `<TYPE>` thuộc `UI`, `BL`, `API`, `UT`, `MT`.
   - **Thứ tự phụ thuộc triển khai (5 nhóm):** Nhóm 01 (`TEN`, `RBAC`) -> Nhóm 02 (`LOC`, `CAT`, `ADP`, `AP`, `PRV`) -> Nhóm 03 (`PAG`, `AUTH`, `POL`, `CAM`) -> Nhóm 04 (`PORT`, `SES`) -> Nhóm 05 (`LEAD`, `STAT`).

4. **`6. Actor & Access Model` — 10 Tác nhân & Mô hình truy cập:**
   - **7 Actor người dùng quản trị/vận hành/khách/dev + 2 Actor hệ thống:**
     - `PA` (Platform Admin), `TA` (Tenant Admin), `NO` (Network Operator), `ME` (Marketing Editor), `MA` (Marketing Approver), `AN` (Analyst), `Guest`, `Developer` (không có quyền production mặc định), `System` (Core WMP/background job), `Adapter` (runtime tích hợp thiết bị).
   - **Mô hình truy cập:** *Default deny*; quyền thực tế = `Permission + Active Tenant Membership + Location Scope + Resource State`. `PA` không mặc nhiên đọc PII/dữ liệu nghiệp vụ của tenant (support access phải cấp riêng, có thời hạn và audit). Quyền xem/xuất PII (`pii.view`/`pii.export`) cấp tách biệt. Toàn bộ `Actor Confirm` ở mức FL đang để `TBD`.
   - **Ma trận truy cập đề xuất (`M`=Manage, `V`=View, `E`=Edit draft, `P`=Publish/Activate, `B`=Bind/upgrade, `A`=Attempt-scoped, `S`=Self/settings):** `PA` quản trị `TEN, RBAC, CAT, ADP`; `TA` quản trị hầu hết module trong tenant (trừ `PORT` chỉ runtime/NO view); `NO` quản trị `LOC, AP, PRV, AUTH, POL, SES` và bind `ADP`, view `CAT, PORT, STAT`; `ME` edit `PAG, CAM, LEAD` và view `LOC, AP, STAT`; `MA` publish `PAG, CAM` và view `LOC, AP, AUTH, LEAD, STAT`; `AN` view `LOC, AP, SES, LEAD, STAT`; `Guest` thao tác `Attempt-scoped` trên `PORT, AUTH, LEAD`.

5. **`7. System Interfaces` — Giao tiếp hệ thống ngoài & Ranh giới tích hợp:**
   - 5 nhóm tích hợp logic: (1) `AP / Controller / Gateway / Cloud` qua Adapter SDK (`validate`, `discover`, `provision`, `authorize`, `control`, `readback`), (2) `RADIUS / AAA` (nếu áp dụng theo kiến trúc vendor xác minh), (3) `Guest browser` (`HTTPS` entry/attempt/render/submit/status), (4) `Admin Identity Provider` & `OTP Provider (optional)`, (5) `Secret / Object Storage`.
   - **Ranh giới tích hợp:** `ADP` contract nhận `requestId, tenantId, bindingId, operation, deadline, payload` và trả `outcome, externalRef, errorCode, retryable, observedAt`. Capability hiệu lực = `catalog × release × binding/runtime evidence` (`Unsupported`/`Unknown` không được gọi hoặc đánh dấu thành công). Các event logic chuẩn: `portal_started`, `page_viewed`, `CTA_clicked`, `form_submitted`, `auth_result`, `authorize_result`, `session_start/update/stop`, `lead_created/submission_linked`, `job_status`.

6. **`8. Non-functional Requirements` — 22 Yêu cầu phi chức năng & 7 Hạng mục mở (`TBD`):**
   - **Performance (`NFR-01`..`NFR-04`):** `NFR-01` (Admin list/search dùng pagination, filter, index, projection); `NFR-02` (Đo latency p50/p95/p99 portal load/auth/authorize end-to-end, target `TBD`); `NFR-03` (Analytics dùng aggregate/bounded query, hiển thị `dataAsOf`, `coverage` và lỗi); `NFR-04` (Job dài chạy async có progress, retry/cancel).
   - **Security & Tenant Isolation (`NFR-05`..`NFR-09`):** `NFR-05` (HTTPS/TLS, mã hóa secret at rest/in transit, không log secret/OTP/token); `NFR-06` (Server check tenant/permission/Location scope mọi nơi, test cross-tenant IDOR & cache isolation); `NFR-07` (Chống CSRF/XSS/injection/SSRF/open redirect/replay, allowlist callback & media URL); `NFR-08` (MFA theo RBAC, revoke session, rate limit login/OTP/API); `NFR-09` (Audit append-only, correlation ID, mask PII, tách quyền `pii.view`/`pii.export`).
   - **Reliability & Availability (`NFR-10`..`NFR-13`):** `NFR-10` (Idempotency, timeout, bounded retry/backoff, reconcile `Unknown`, dedupe & out-of-order event); `NFR-11` (Không fail-open khi identity/policy/capability chưa xác minh — dùng default campaign hợp lệ hoặc lỗi an toàn); `NFR-12` (Sao lưu cấu hình, DB, media, audit và test restore/rollback; RPO/RTO/SLA `TBD`); `NFR-13` (Giới hạn blast radius theo tenant/binding, circuit breaker & resource limit).
   - **Usability & Compatibility (`NFR-14`..`NFR-16`):** `NFR-14` (Admin desktop responsive, Portal mobile-first, test trên captive browser/OS phổ biến theo device matrix `TBD`); `NFR-15` (UI đủ trạng thái loading/empty/error/permission/capability, không báo thành công giả); `NFR-16` (Locale/timezone rõ ràng, accessibility cơ bản).
   - **Data Protection & Governance (`NFR-17`..`NFR-19`):** `NFR-17` (Data minimization, consent theo purpose, retention/erasure, legal hold); `NFR-18` (Không đưa PII thô vào event/log, file export tạm có hạn, chống CSV formula injection); `NFR-19` (Snapshot attribution, version immutable, UTC, provenance, không đồng nhất MAC với con người).
   - **Observability & Maintainability (`NFR-20`..`NFR-22`):** `NFR-20` (Structured logs, metrics, trace, adapter health, queue depth, data lag, alert); `NFR-21` (Contract tests cho Adapter release, compatibility test phần cứng thật, E2E regression); `NFR-22` (Versioned SDK/API schema, backward compatibility, rollback plan, runbook).
   - **Open Items (`TBD-01`..`TBD-07`):** Quy mô tải/tenant/AP (`TBD-01`), danh mục vendor/model/firmware/access method (`TBD-02`), chỉ tiêu latency/SLA/RPO/RTO (`TBD-03`), Auth/OTP provider & domain/TLS (`TBD-04`), chính sách consent/retention/legal (`TBD-05`), ưu tiên phase/role matrix/quota/rate limit (`TBD-06`), và SDK runtime/signing/sandbox/schema vật lý ở `SDS` (`TBD-07`).

---
### 2.2. `20261208-FL_SRS-TEN-v1.0.xlsx` — Quản lý Tenant (`TEN`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-TEN-v1.0.xlsx` (`WMP_SRS_Feature_TEN`, Module: *Tenant Management*, Code: `TEN`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`, Document Status: *Draft for review*).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (14r), `5. Functional Requirements` (60r), `6. Business Rules` (11r), `7. Business Flows` (50r), `8. Data Definition` (22r), `9. Wireframe` (28r).
- **Menu Position:** `WMP > Quản trị nền tảng > Tenant` | **Related Features:** `RBAC, LOC, AP, CAM, PORT, LEAD`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Cô lập không gian vận hành, cấu hình thương hiệu và giới hạn tài nguyên cho từng khách hàng (List, Create, Settings, Resource Limits, Activation, Suspension, Branding, Tenant Context, Retention Settings, Archive). *Out of scope:* Tính phí, thanh toán, marketplace, tự đăng ký SaaS.
- **Tác nhân (Confirm: `TBD`):** `PA – Platform Admin` (quản trị vòng đời/quota tenant), `TA – Tenant Admin` (branding, settings, retention), `System` (resolve & kiểm tra Tenant Context).

#### Yêu cầu chức năng (`TEN-FR-01`..`TEN-FR-10`)
- **`TEN-FR-01` (PA):** Xem, tìm kiếm theo mã/tên, lọc trạng thái; hiển thị số AP, số user, ngày tạo, trạng thái.
- **`TEN-FR-02` (PA):** Tạo tenant trạng thái `Draft` (mã, tên, timezone, locale, email TA được mời); chỉ `Active` sau thiết lập tối thiểu.
- **`TEN-FR-03` (TA):** Xem/sửa tên hiển thị, logo, màu chủ đạo, locale, timezone; xem quota do `PA` cấp.
- **`TEN-FR-04` (PA):** Cấu hình giới hạn AP, user, dung lượng media; kiểm tra usage và chặn tăng tài nguyên vượt quota.
- **`TEN-FR-05` (PA):** Kích hoạt tenant (`Active`) sau khi có ít nhất 1 `TA` hoạt động; ghi audit.
- **`TEN-FR-06` (PA):** Tạm ngừng (`Suspended`) hoặc khôi phục tenant; chặn đăng nhập quản trị và yêu cầu cấp quyền WiFi mới; hiển thị trạng thái các phiên hiện hữu.
- **`TEN-FR-07` (TA):** Cấu hình branding portal (logo, màu, tiêu đề, ngôn ngữ mặc định, domain đã xác minh nếu dùng).
- **`TEN-FR-08` (System):** Xác định tenant từ membership của phiên quản trị hoặc binding portal đã xác minh; kiểm tra tenant ở mọi truy vấn/thao tác.
- **`TEN-FR-09` (TA):** Cấu hình thời hạn lưu dữ liệu lead, consent, session/event theo loại trong giới hạn được duyệt.
- **`TEN-FR-10` (PA):** Đóng (`Archived`) tenant sau khi kiểm tra không còn AP/job/chiến dịch hoạt động; vô hiệu truy cập, xuất dữ liệu cho phép và đưa vào quy trình lưu giữ/xóa.
- *FR to Task Mapping:* 48 task (`TEN-API-001..010`, `TEN-UI-001..009`, `TEN-BL-001..009`, `TEN-UT-001..010`, `TEN-MT-001..010`).

#### Quy tắc nghiệp vụ (`TEN-BR-01`..`TEN-BR-09`)
- **`TEN-BR-01` (Unique Tenant Code):** `TenantCode` duy nhất toàn hệ thống, bất biến sau tạo (chuẩn hóa khoảng trắng và hoa/thường).
- **`TEN-BR-02` (Tenant State):** `Draft -> Active -> Suspended -> Active` hoặc `Archived` (`Archived` không thể kích hoạt lại; chỉ đóng khi hết AP đang quản lý và job chưa kết thúc).
- **`TEN-BR-03` (Tenant Isolation):** Mọi bản ghi tenant-scoped mang `TenantId`; server kiểm tra membership/scope/quan hệ cùng tenant, từ chối truy cập chéo kể cả khi ID hợp lệ.
- **`TEN-BR-04` (Admin Bootstrap):** Không `Active` nếu chưa có `TA` hoạt động; lời mời hết hạn phải phát hành lại; không dùng mật khẩu mặc định dùng chung.
- **`TEN-BR-05` (Quota Enforcement):** `Quota = null` nghĩa là không giới hạn nếu `PA` cấu hình rõ; check quota atomically khi tạo; giảm quota không xóa tài nguyên cũ nhưng chặn tăng mới.
- **`TEN-BR-06` (Domain Ownership):** Chỉ domain chứng minh sở hữu và có HTTPS hợp lệ mới dùng làm portal; domain duy nhất theo tenant.
- **`TEN-BR-07` (Suspension Behavior):** Chặn portal session mới & thao tác quản trị; không tự giả định đã ngắt phiên mạng đang chạy (`SES` ngắt nếu adapter hỗ trợ, ghi nhận trạng thái chưa xác nhận nếu không).
- **`TEN-BR-08` (Retention Policy):** Không giảm thời hạn dưới mức giữ bắt buộc; lịch xóa/ẩn danh có audit, không xóa dữ liệu đang bị `legal hold`.
- **`TEN-BR-09` (Audit):** Lưu actor, tenant, operation, UTC, diff trước/sau đã che dữ liệu nhạy cảm, kết quả (không ghi credential).

#### Luồng nghiệp vụ (`TEN-FL-01`..`TEN-FL-03`)
- **`TEN-FL-01` (Create and Activate Tenant — PA):** Nhập mã/tên/timezone/locale/email `TA` -> tạo `Draft` & gửi lời mời qua `RBAC` -> `TA` chấp nhận -> `PA` kích hoạt `Active`. *Ngoại lệ:* trùng mã (lỗi trường), lời mời hết hạn (giữ `Draft`, gửi lại), chưa có `TA` (chặn kích hoạt).
- **`TEN-FL-02` (Change Settings and Quota — PA, TA):** `TA` sửa branding/timezone (validate file/locale) -> `PA` sửa quota -> `System` kiểm tra quota trước khi tạo AP. *Ngoại lệ:* quota thấp hơn usage (cảnh báo, chặn tăng), domain chưa xác minh (giữ domain cũ).
- **`TEN-FL-03` (Suspend or Archive Tenant — PA):** Xem ảnh hưởng & xác nhận -> `Suspended`, thu hồi quyền và chặn authorize mới -> `SES` ngắt phiên có hỗ trợ -> đóng `Archived` sau khi xử lý hết AP/job. *Ngoại lệ:* adapter không hỗ trợ ngắt (cảnh báo xử lý ngoài hệ thống), còn AP/job (từ chối đóng).

#### Mô hình dữ liệu & Wireframe
- **`01. Tenant`:** `TenantId` (`UUID`, PK/Unique), `TenantCode` (`Text`, Unique), `Name`, `Status` (`Draft/Active/Suspended/Archived`), `TimeZone` (IANA), `Locale`, `CreatedAt` (UTC), `RowVersion` (`Integer`).
- **`02. TenantSettings`:** `TenantId` (`UUID`, FK/Unique), `Branding` (`JSON`: logo, màu, tiêu đề), `PortalDomain` (`Text`, Unique), `DomainStatus` (`Unverified/Verified/Failed`), `Quota` (`JSON`: AP, user, media bytes), `Retention` (`JSON`), `Version` (`Integer`).
- **Wireframe:** *I. Danh sách tenant* (mã, tên, trạng thái, AP/Quota, tạo mới/tạm ngừng); *II. Thiết lập tenant* (mã read-only, tên, timezone, locale, logo, màu, quota, domain, retention); *III. Mobile View*.

---

### 2.3. `20261208-FL_SRS-RBAC-v1.0.xlsx` — Quản lý người dùng và phân quyền (`RBAC`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-RBAC-v1.0.xlsx` (`WMP_SRS_Feature_RBAC`, Module: *User & Access Management*, Code: `RBAC`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (16r), `5. Functional Requirements` (62r), `6. Business Rules` (11r), `7. Business Flows` (49r), `8. Data Definition` (43r), `9. Wireframe` (24r).
- **Menu Position:** `WMP > Thiết lập > Người dùng & phân quyền` | **Related Features:** `TEN, LOC, AP, PAG, CAM, SES, LEAD, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Quản lý danh tính quản trị, membership, role và quyền theo Tenant/Location (Admin Login, Invite User, Accept Invitation, User List, Role Configuration, Assign Role & Scope, Tenant Switch, Revoke Membership, Permission Evaluation, Audit Log). *Out of scope:* Xác thực khách WiFi (`AUTH`), tích hợp SSO chuyên biệt chưa chốt.
- **Tác nhân (Confirm: `TBD`):** `PA`, `TA`, `NO`, `ME`, `MA`, `AN`, `System`.

#### Yêu cầu chức năng (`RBAC-FR-01`..`RBAC-FR-10`)
- **`RBAC-FR-01` (PA, TA, NO, ME, MA, AN):** Đăng nhập quản trị qua cơ chế danh tính cấu hình; thông báo lỗi chung, đăng xuất, hủy phiên.
- **`RBAC-FR-02` (PA, TA):** Mời người dùng qua email vào tenant, chọn role, phạm vi Location và thời hạn lời mời; phát link dùng 1 lần.
- **`RBAC-FR-03` (System):** Xác minh token lời mời, email và thời hạn; tạo/liên kết `User` và `Membership` khi chấp nhận.
- **`RBAC-FR-04` (PA, TA):** Tìm kiếm/lọc danh sách membership theo role, trạng thái, Location; `PA` chỉ xem trong phạm vi cho phép.
- **`RBAC-FR-05` (TA):** Xem role mặc định, tạo/sửa role tenant từ tập permission được cấp (không vượt quyền `TA`).
- **`RBAC-FR-06` (TA):** Cập nhật role và phạm vi Location của membership; hiển thị quyền hiệu lực trước khi lưu.
- **`RBAC-FR-07` (TA, NO, ME, MA, AN):** Chuyển tenant có membership `Active`; tải lại quyền, cache và dữ liệu theo context mới.
- **`RBAC-FR-08` (TA):** Tạm khóa/thu hồi membership; vô hiệu quyền ngay tại request tiếp theo và thu hồi phiên/refresh token liên quan.
- **`RBAC-FR-09` (System):** Kiểm tra permission, tenant, location và trạng thái đối tượng tại server cho mỗi request (`401`/`403` hoặc `404` che sự tồn tại).
- **`RBAC-FR-10` (PA, TA):** Ghi và tra cứu lịch sử đăng nhập, đổi role/scope, publish, thao tác thiết bị/session và xuất PII theo quyền.
- *FR to Task Mapping:* 47 task (`RBAC-API-001..009`, `RBAC-UI-001..009`, `RBAC-BL-001..009`, `RBAC-UT-001..010`, `RBAC-MT-001..010`).

#### Quy tắc nghiệp vụ (`RBAC-BR-01`..`RBAC-BR-09`)
- **`RBAC-BR-01` (Default Deny):** Thiếu permission hoặc scope thì từ chối; ẩn nút UI không thay thế kiểm tra server.
- **`RBAC-BR-02` (Membership Unique):** Tối đa 1 membership per `(TenantId, UserId)`; nhiều role hợp nhất permission trong phạm vi gán, không mở rộng scope ngầm.
- **`RBAC-BR-03` (Last Tenant Admin):** Không thu hồi/hạ quyền `TA` hoạt động cuối cùng (kiểm tra đồng thời trong transaction).
- **`RBAC-BR-04` (Privilege Boundary):** `TA` không cấp quyền platform hoặc vượt quyền mình có; `PA` không mặc nhiên đọc lead/PII tenant.
- **`RBAC-BR-05` (Location Scope):** `AllLocations` hoặc danh sách Location (bao gồm node con cháu hiện hữu cùng tenant); scope rỗng không cấp quyền location.
- **`RBAC-BR-06` (Invitation Security):** Token ngẫu nhiên, lưu hash, dùng 1 lần, có hạn, không ghi log; gửi lại làm vô hiệu lời mời cũ.
- **`RBAC-BR-07` (Revocation):** Sau thu hồi, request mới bị chặn ngay dù access token chưa hết hạn (qua permission cache / `AuthVersion`).
- **`RBAC-BR-08` (Audit Immutability):** Audit append-only với người dùng nghiệp vụ; mask PII/secret; lưu `actor, action, resourceId, outcome, timestamp, correlationId`.
- **`RBAC-BR-09` (Login Protection):** Giới hạn số lần thử đăng nhập, MFA cho `PA`/`TA`; lỗi không tiết lộ email tồn tại.

#### Luồng nghiệp vụ (`RBAC-FL-01`..`RBAC-FL-03`)
- **`RBAC-FL-01` (Invite and Assign User — TA):** Nhập email/role/scope -> tạo invitation `Pending` -> người được mời mở link & xác thực -> membership `Active` -> hiển thị quyền. *Ngoại lệ:* email đã có membership (chuyển sang cập nhật role), token hết hạn/đã dùng (từ chối, gửi lại).
- **`RBAC-FL-02` (Change Role and Scope — TA):** Chọn role/Location -> preview quyền hiệu lực -> xác nhận (check không vượt quyền & không mất `TA` cuối) -> tăng `AuthVersion` -> request kế tiếp đánh giá lại. *Ngoại lệ:* đối tượng ngoài tenant (từ chối), hạ `TA` cuối (từ chối).
- **`RBAC-FL-03` (Revoke and Audit — TA):** Xác nhận thu hồi -> check `TA` cuối, chuyển `Revoked` & hủy session -> API cũ bị từ chối -> tra audit đã mask theo tenant. *Ngoại lệ:* không đủ quyền (`403` + audit), thu hồi lặp (trả trạng thái hiện tại).

#### Mô hình dữ liệu & Wireframe
- **`01. User`:** `UserId` (`UUID`), `Email` (`Text`, Unique), `DisplayName`, `Status` (`Active/Disabled`).
- **`02. Membership`:** `MembershipId` (`UUID`), `TenantId`, `UserId` (composite unique `TenantId+UserId`), `RoleIds` (`Array`), `LocationScope` (`JSON`), `Status` (`Invited/Active/Suspended/Revoked`), `AuthVersion` (`Integer`).
- **`03. Role`:** `RoleId` (`UUID`), `TenantId` (nullable cho role mẫu nền tảng), `Name`, `Permissions` (`Array`).
- **`04. Invitation`:** `InvitationId` (`UUID`), `TenantId`, `Email`, `TokenHash` (Unique), `ExpiresAt` (UTC), `Status` (`Pending/Accepted/Expired/Revoked`).
- **`05. AuditLog`:** `AuditId` (`UUID`), `TenantId` (nullable cho thao tác platform), `ActorId`, `Action`, `ResourceId`, `Outcome` (`Success/Denied/Failed`), `OccurredAt` (UTC), `Detail` (`JSON`), `CorrelationId`.
- **Wireframe:** *I. Người dùng & phân quyền*; *II. Mời / chỉnh sửa membership* (kèm bảng quyền hiệu lực read-only); *III. Mobile View*.

---

### 2.4. `20261208-FL_SRS-LOC-v1.0.xlsx` — Quản lý địa điểm (`LOC`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-LOC-v1.0.xlsx` (`WMP_SRS_Feature_LOC`, Module: *Location Management*, Code: `LOC`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (15r), `5. Functional Requirements` (56r), `6. Business Rules` (10r), `7. Business Flows` (49r), `8. Data Definition` (32r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Hạ tầng > Địa điểm` | **Related Features:** `TEN, RBAC, AP, CAM, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Tổ chức địa điểm theo cây (`Site/Building/Floor/Zone`) để gán AP, phân quyền, phân phối chiến dịch và tổng hợp thống kê; hỗ trợ Floor Plan và ghim tọa độ AP (`X/Y`). *Out of scope:* Bản đồ RF, thiết kế phủ sóng, định vị chính xác người dùng.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO`, `ME`, `MA`, `AN`, `System`.

#### Yêu cầu chức năng (`LOC-FR-01`..`LOC-FR-09`)
- **`LOC-FR-01` (TA, NO, ME, MA, AN):** Hiển thị cây Location theo scope và số AP trực thuộc; tìm theo mã/tên.
- **`LOC-FR-02` (TA, NO):** Tạo `Site`, `Building`, `Floor`, `Zone` với mã, tên, parent, địa chỉ/tầng.
- **`LOC-FR-03` (TA, NO):** Sửa tên, mô tả, địa chỉ, thứ tự, timezone override (không đổi `LocationId`).
- **`LOC-FR-04` (TA):** Di chuyển node cùng tenant; preview ảnh hưởng tới AP, RBAC scope, campaign và báo cáo trước xác nhận.
- **`LOC-FR-05` (TA, NO):** Tải lên sơ đồ tầng (`FloorPlan`), thay phiên bản, preview; kiểm tra loại file, kích thước, quota.
- **`LOC-FR-06` (TA, NO):** Gán tọa độ tương đối `X/Y` (`0..1`) cho AP thuộc Floor/Zone; di chuyển hoặc xóa pin.
- **`LOC-FR-07` (TA, NO, ME, MA, AN):** Xem chi tiết AP, trạng thái, campaign target và đường dẫn cây theo quyền.
- **`LOC-FR-08` (TA):** Vô hiệu (`Archive`) node khi không còn node con, AP hoặc campaign tham chiếu hoạt động; giữ lịch sử.
- **`LOC-FR-09` (System):** Trả danh sách node con cháu theo cây hiện tại cho `RBAC` và `CAM`; ghi snapshot `LocationId`/path vào sự kiện.
- *FR to Task Mapping:* 43 task (`LOC-API-001..009`, `LOC-UI-001..008`, `LOC-BL-001..007`, `LOC-UT-001..009`, `LOC-MT-001..009`).

#### Quy tắc nghiệp vụ (`LOC-BR-01`..`LOC-BR-08`)
- **`LOC-BR-01` (Location Hierarchy):** `Tenant -> Site -> Building -> Floor -> Zone` (cho phép `Site` chứa trực tiếp `Zone` cho điểm nhỏ; cấm vòng lặp).
- **`LOC-BR-02` (Code Uniqueness):** `LocationCode` duy nhất trong Tenant, không đổi khi di chuyển.
- **`LOC-BR-03` (Parent Tenant):** Parent phải cùng tenant và `Active`; node không thể là parent của chính nó hay tổ tiên của parent đích.
- **`LOC-BR-04` (Movement Impact):** Move không đổi `APId`, đánh giá lại RBAC scope & CAM target theo cây mới, event lịch sử giữ snapshot cũ.
- **`LOC-BR-05` (Floor Plan Coordinates):** `X/Y` chuẩn hóa `0..1`; pin chỉ tham chiếu AP cùng Floor/Zone con; thay ảnh hỏi xác nhận hoặc đặt lại pin.
- **`LOC-BR-06` (Archive Dependency):** Chặn archive nếu còn child `Active`, AP chưa chuyển/retire, campaign target hiệu lực; không cascade delete.
- **`LOC-BR-07` (Scoped Visibility):** Chỉ xem tài nguyên trong scope (có thể thấy tên node tổ tiên tối thiểu để điều hướng).
- **`LOC-BR-08` (TimeZone Inheritance):** Location override timezone hoặc kế thừa từ Tenant; `CAM` giữ timezone đã ghi rõ trong schedule.

#### Luồng nghiệp vụ (`LOC-FL-01`..`LOC-FL-03`)
- **`LOC-FL-01` (Create Location Tree — TA, NO):** Chọn loại & parent -> nhập mã/tên/địa chỉ -> lưu node `Active` vào cây.
- **`LOC-FL-02` (Move Location — TA):** Chọn parent mới (check vòng lặp/cùng tenant) -> xem preview ảnh hưởng AP/scope/CAM -> cập nhật atomically & làm mới cache *(xử lý concurrency qua `RowVersion`)*.
- **`LOC-FL-03` (Manage Floor Plan — NO):** Upload ảnh sơ đồ (check định dạng/quota, lưu version) -> ghim tọa độ AP cùng tầng -> xử lý giữ/đặt lại pin khi thay ảnh.

#### Mô hình dữ liệu & Wireframe
- **`01. Location`:** `LocationId` (`UUID`), `TenantId`, `ParentId`, `LocationCode` (unique per tenant), `Name`, `Type` (`Site/Building/Floor/Zone`), `Address`, `TimeZone`, `SortOrder`, `Status` (`Active/Archived`), `RowVersion`.
- **`02. FloorPlan`:** `PlanId` (`UUID`), `TenantId`, `FloorId`, `AssetId`, `Version` (unique `FloorId+Version`), `IsActive`.
- **`03. APPin`:** `PinId` (`UUID`), `TenantId`, `PlanId`, `APId` (unique `PlanId+APId`), `X` (`0..1`), `Y` (`0..1`).
- **Wireframe:** *I. Cây địa điểm*; *II. Thông tin địa điểm / sơ đồ*; *III. Mobile View*.

---

### 2.5. `20261208-FL_SRS-CAT-v1.0.xlsx` — Quản lý Vendor và Catalog (`CAT`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-CAT-v1.0.xlsx` (`WMP_SRS_Feature_CAT`, Module: *Vendor & Catalog Management*, Code: `CAT`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (56r), `6. Business Rules` (10r), `7. Business Flows` (49r), `8. Data Definition` (29r), `9. Wireframe` (26r).
- **Menu Position:** `WMP > Quản trị nền tảng > Vendor & Catalog` | **Related Features:** `ADP, AP, PRV`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Chuẩn hóa hãng, model, phiên bản firmware và capability làm cơ sở chọn Adapter (Platform-level catalog). *Out of scope:* Quản lý kho thiết bị, license vendor, kiểm thử chứng nhận phần cứng thực tế.
- **Tác nhân (Confirm: `TBD`):** `PA` (quản trị catalog), `TA`/`NO` (chỉ đọc catalog đã công bố), `System` (so khớp model từ discovery).

#### Yêu cầu chức năng (`CAT-FR-01`..`CAT-FR-09`)
- **`CAT-FR-01` (PA, TA, NO):** Xem/tìm kiếm Vendor, model và trạng thái khả dụng (`TA`/`NO` chỉ đọc bản đã công bố).
- **`CAT-FR-02` (PA):** Tạo/sửa Vendor (mã, tên, website tham khảo, trạng thái `Draft/Active/Retired`).
- **`CAT-FR-03` (PA):** Khai báo `DeviceModel` thuộc Vendor (`AP/Controller/Gateway`), mã model chuẩn, phương thức kết nối hỗ trợ (`ConnectionModes`).
- **`CAT-FR-04` (PA):** Khai báo firmware/controller version đã xác minh (khoảng/danh sách), nguồn bằng chứng và kết quả test.
- **`CAT-FR-05` (PA):** Khai báo capability chuẩn (`discover, provision, status, authorize, disconnect, policy, session, traffic, event`) với trạng thái `Supported`/`Unsupported`/`Unknown`.
- **`CAT-FR-06` (PA, TA, NO):** Xem các Adapter release tương thích theo model/firmware và giới hạn capability (mapping do `ADP` sở hữu).
- **`CAT-FR-07` (PA):** Công bố catalog hợp lệ cho tenant sau khi kiểm tra mã, quan hệ, phiên bản và bằng chứng.
- **`CAT-FR-08` (PA):** Ngừng (`Retire`) model/vendor cho AP mới; hiển thị AP/Adapter ảnh hưởng, giữ cấu hình & lịch sử thiết bị đang dùng.
- **`CAT-FR-09` (System):** So khớp Vendor/model/firmware từ discovery với catalog; nếu không khớp duy nhất thì đánh dấu xác nhận thủ công (`NeedsReview`).
- *FR to Task Mapping:* 43 task (`CAT-API-001..009`, `CAT-UI-001..008`, `CAT-BL-001..007`, `CAT-UT-001..009`, `CAT-MT-001..009`).

#### Quy tắc nghiệp vụ (`CAT-BR-01`..`CAT-BR-08`)
- **`CAT-BR-01` (Vendor Code):** `VendorCode` duy nhất toàn platform, không tái sử dụng mã đã retire.
- **`CAT-BR-02` (Model Code):** `ModelCode` duy nhất theo `VendorId`; cả Vendor và Model phải `Active` cho binding mới.
- **`CAT-BR-03` (Firmware Match):** Chỉ dùng parser/range theo quy ước version của từng hãng (không so sánh chuỗi tùy tiện); `Unknown`/ambiguous không tự chọn release.
- **`CAT-BR-04` (Capability Truth):** `Supported` bắt buộc có bằng chứng/test ref; `Unknown` ≠ `Supported`; capability runtime = giao của `catalog × release × binding × quan sát thực tế`.
- **`CAT-BR-05` (Catalog Visibility):** Chỉ `PA` sửa catalog; `TA`/`NO` đọc model đã publish (kể cả model retired nếu AP hiện hữu đang dùng).
- **`CAT-BR-06` (No Cascade):** Retire không xóa AP, phiên, binding hay thống kê; chỉ chặn gán mới.
- **`CAT-BR-07` (Versioned Changes):** Thay đổi capability/compatibility lưu `Revision`, đánh giá tác động và không tự nâng cấp Adapter đang chạy.
- **`CAT-BR-08` (Evidence):** Ghi nguồn tài liệu/test case, ngày, người xác nhận. Danh sách vendor/model thực tế là `TBD`, không tự tuyên bố hỗ trợ.

#### Luồng nghiệp vụ (`CAT-FL-01`..`CAT-FL-03`)
- **`CAT-FL-01` (Publish Vendor and Model — PA):** Tạo Vendor (`Draft`) -> tạo Model & firmware mapping -> khai báo capability + evidence và Publish (`Active`).
- **`CAT-FL-02` (Resolve Discovered Model — System):** Nhận metadata từ `PRV` -> chuẩn hóa alias -> so khớp catalog -> trả model/compatibility nếu duy nhất *(lệch/đa nghĩa/firmware Unknown -> `NeedsReview`)*.
- **`CAT-FL-03` (Retire Catalog Item — PA):** Xem AP/Adapter phụ thuộc -> xác nhận Retire -> chặn binding mới, cảnh báo migration cho AP cũ.

#### Mô hình dữ liệu & Wireframe
- **`01. Vendor`:** `VendorId`, `VendorCode` (Unique), `Name`, `Website`, `Status` (`Draft/Active/Retired`).
- **`02. DeviceModel`:** `ModelId`, `VendorId`, `ModelCode` (unique per VendorId), `Name`, `DeviceType` (`AP/Controller/Gateway`), `ConnectionModes` (`Array`: `Direct/Controller/Cloud/RADIUS`), `Status`.
- **`03. ModelCapability`:** `CapabilityId`, `ModelId`, `FirmwareConstraint`, `Capability`, `Support` (`Supported/Unsupported/Unknown`), `Evidence`, `VerifiedAt` (UTC), `Revision`.
- **Wireframe:** *I. Vendor & Catalog*; *II. Model & capability*; *III. Mobile View*.

---
### 2.6. `20261208-FL_SRS-AP-v1.0.xlsx` — Quản lý Access Point (`AP`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-AP-v1.0.xlsx` (`WMP_SRS_Feature_AP`, Module: *Access Point Management*, Code: `AP`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (15r), `5. Functional Requirements` (62r), `6. Business Rules` (10r), `7. Business Flows` (49r), `8. Data Definition` (38r), `9. Wireframe` (28r).
- **Menu Position:** `WMP > Hạ tầng > Access Point` | **Related Features:** `LOC, CAT, ADP, PRV, CAM, SES, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Quản lý inventory AP, nhóm AP (`APGroup`), ánh xạ SSID (`SSIDMapping`), vị trí và trạng thái thiết bị theo tenant (List/Search, Register, Edit, Group, SSID Mapping, Bind Adapter Release, Bulk Import, Health Detail, Retire, Identity Resolution). *Out of scope:* Điều khiển RF chuyên sâu, quản lý mạng ngoài capability đã công bố.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO` (quản trị đầy đủ), `ME`, `MA`, `AN` (chỉ xem danh sách), `System` (resolve định danh AP/SSID/tenant).

#### Yêu cầu chức năng (`AP-FR-01`..`AP-FR-10`)
- **`AP-FR-01` (TA, NO, ME, MA, AN):** Danh sách AP theo scope; tìm theo tên/mã/serial, lọc theo Location, group, Vendor, SSID, trạng thái.
- **`AP-FR-02` (TA, NO):** Khai báo AP thủ công hoặc từ discovery (mã, model, serial/định danh nguồn, MAC nếu có, Location, connection binding).
- **`AP-FR-03` (TA, NO):** Sửa tên, mô tả, tag, Location, inventory; không đổi định danh dùng đối soát khi chưa kiểm tra.
- **`AP-FR-04` (TA, NO):** Tạo/sửa/archive nhóm AP theo tenant, gán/bỏ nhiều AP trong phạm vi quyền.
- **`AP-FR-05` (TA, NO):** Khai báo SSID quan sát/quản lý (`ExternalSSIDId`, AP/binding, `PortalEnabled`); không đồng nhất chỉ theo tên SSID.
- **`AP-FR-06` (TA, NO):** Chọn Adapter release tương thích đã publish và `ConnectionProfile` từ `ADP`/`PRV`; xem capability hiệu lực, xác nhận đổi binding.
- **`AP-FR-07` (TA, NO):** Tải CSV mẫu, validate từng dòng, preview lỗi/trùng, xác nhận import; chống tạo trùng khi retry.
- **`AP-FR-08` (TA, NO):** Xem desired config, observed status, lần đồng bộ, firmware, capability, lỗi gần nhất và job `PRV`; phân biệt `Unknown` và `Offline`.
- **`AP-FR-09` (TA, NO):** Ngừng quản lý (`Retire`) AP sau deprovision hoặc xác nhận xử lý ngoài hệ thống; loại khỏi target mới, giữ lịch sử.
- **`AP-FR-10` (System):** Ánh xạ `ExternalDeviceId`, `ConnectionProfile`, SSID và tenant từ dữ liệu xác minh; không tin tham số redirect tự khai.
- *FR to Task Mapping:* 47 task (`AP-API-001..010`, `AP-UI-001..009`, `AP-BL-001..008`, `AP-UT-001..010`, `AP-MT-001..010`).

#### Quy tắc nghiệp vụ (`AP-BR-01`..`AP-BR-08`)
- **`AP-BR-01` (AP Identity):** `APCode` duy nhất theo tenant; `(ConnectionProfileId, ExternalDeviceId)` duy nhất theo nguồn; không dùng MAC/serial làm khóa toàn cầu nếu nguồn không bảo đảm.
- **`AP-BR-02` (Tenant and Location):** AP thuộc tenant và Location `Active`; không gán chéo tenant.
- **`AP-BR-03` (Binding Required):** Mỗi AP quản lý có 1 binding `Active` tại một thời điểm; nhiều AP có thể dùng chung release/profile.
- **`AP-BR-04` (SSID Identity):** `ExternalSSIDId` duy nhất trong phạm vi AP/profile; 1 AP có nhiều SSID và 1 SSID có thể ánh xạ nhiều AP.
- **`AP-BR-05` (Lifecycle):** `Registered -> Managed -> Retired` (`Managed` chỉ khi `PRV` xác nhận provisioning); tình trạng kết nối (`Online/Offline/Unknown/Stale`) độc lập với lifecycle.
- **`AP-BR-06` (Retire Effects):** Không xóa lịch sử; chặn target/authorize mới; đối chiếu campaign target & session hiện hữu trước xác nhận.
- **`AP-BR-07` (Health Semantics):** `Offline` chỉ khi có bằng chứng vendor hoặc quá ngưỡng heartbeat; thiếu telemetry là `Unknown`/`Stale` kèm `LastObservedAt`.
- **`AP-BR-08` (Import Idempotency):** Có `ImportId` và row key; retry không lặp bản ghi; không ghi dòng lỗi.

#### Luồng nghiệp vụ (`AP-FL-01`..`AP-FL-03`)
- **`AP-FL-01` (Register and Bind AP — NO):** Nhập identity/model/Location -> chọn adapter release/profile (kiểm tra tương thích firmware/capability) -> lưu `Registered` & binding, chuyển sang `PRV` provision.
- **`AP-FL-02` (Manage Groups and SSIDs — NO):** Tạo nhóm & gán AP theo scope -> ánh xạ `ExternalSSIDId` -> xem campaign liên quan trước khi sửa.
- **`AP-FL-03` (Retire AP — NO):** Xem target/session/job liên quan -> xác nhận deprovision qua `PRV` (hoặc xác nhận thủ công) -> chuyển `Retired`, vô hiệu target/binding, giữ snapshot lịch sử.

#### Mô hình dữ liệu & Wireframe
- **`01. AccessPoint`:** `APId`, `TenantId`, `APCode` (unique per TenantId), `Name`, `LocationId`, `ModelId`, `Serial`, `MAC`, `Firmware`, `Lifecycle` (`Registered/Managed/Retired`), `Health` (`Online/Offline/Unknown/Stale`), `LastObservedAt` (UTC), `RowVersion`.
- **`02. APGroup`:** `GroupId`, `TenantId`, `Name` (unique per tenant), `Status` (`Active/Archived`).
- **`03. APGroupMember`:** `GroupId`, `APId` (composite unique `GroupId+APId`), `TenantId`.
- **`04. SSIDMapping`:** `MappingId`, `TenantId`, `APId`, `ExternalSSIDId` (unique per AP/profile), `SSIDName`, `PortalEnabled` (Desired), `ObservedEnabled` (Observed).
- **Wireframe:** *I. Access Point*; *II. Thông tin AP* (hiển thị capability read-only); *III. Mobile View*.

---

### 2.7. `20261208-FL_SRS-ADP-v1.0.xlsx` — Quản lý Adapter và SDK (`ADP`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-ADP-v1.0.xlsx` (`WMP_SRS_Feature_ADP`, Module: *Adapter Management & SDK*, Code: `ADP`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (14r), `5. Functional Requirements` (60r), `6. Business Rules` (11r), `7. Business Flows` (49r), `8. Data Definition` (37r), `9. Wireframe` (28r).
- **Menu Position:** `WMP > Quản trị nền tảng > Adapter` | **Related Features:** `CAT, AP, PRV, PORT, POL, SES, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Định nghĩa hợp đồng nghiệp vụ chuẩn (`SDK Contract`) và quản lý vòng đời `AdapterRelease`, tách Core khỏi Vendor. *Out of scope:* Ngôn ngữ lập trình, package registry, CI/CD, class design chi tiết (thuộc `SDS`).
- **Tác nhân (Confirm: `TBD`):** `PA` (Adapter Registry, Publish, Manifest, Rollback, Retire), `NO` (Compatibility Selection, Upgrade/Rollback), `Developer` (SDK Contract, Publish, Manifest), `Adapter` (thực thi contract, normalize events), `System`.

#### Yêu cầu chức năng (`ADP-FR-01`..`ADP-FR-10`)
- **`ADP-FR-01` (PA):** Đăng ký Adapter theo Vendor, mã, tên, SDK contract version, mô tả, người bảo trì.
- **`ADP-FR-02` (Developer, Adapter):** SDK cung cấp contract chuẩn 12 phương thức: `validateConnection`, `discoverDevices`, `getDeviceInfo`, `getDeviceStatus`, `provision`, `deprovision`, `authorizeClient`, `disconnectClient`, `applyPolicy`, `getSessions`, `getStatistics`, `handleEvent`.
- **`ADP-FR-03` (PA, Developer):** Đăng ký artifact/version, checksum, chữ ký/nguồn tin cậy, manifest, compatibility và kết quả test contract; publish sau kiểm tra.
- **`ADP-FR-04` (PA, Developer):** Khai báo `Capability Manifest` (`Supported`/`Unsupported`/`Unknown`), mode kết nối, config schema, secret refs và constraints theo release/model/firmware.
- **`ADP-FR-05` (System, Adapter):** Nhận `operation, tenant, binding, requestId, deadline, payload` chuẩn; trả `outcome, external reference, error code, retryable, observedAt` (không trả secret).
- **`ADP-FR-06` (Adapter, System):** Chuẩn hóa event envelope (`eventId, tenant binding, external device/session ID, type, occurredAt, receivedAt, payload`), kiểm tra chữ ký/nguồn.
- **`ADP-FR-07` (NO, System):** Liệt kê release tương thích với catalog và thiết bị; nêu rõ lý do không hỗ trợ, không tự chọn `Unknown`.
- **`ADP-FR-08` (PA, NO):** Nâng cấp release cho binding/AP sau validate & kiểm tra capability; giữ release cũ và rollback có điều kiện khi lỗi.
- **`ADP-FR-09` (System):** Cô lập thực thi Adapter theo tenant context, quyền/secret tối thiểu, timeout và giới hạn tài nguyên; không cho truy cập dữ liệu ngoài context.
- **`ADP-FR-10` (PA):** Deprecate/Retire release, hiển thị binding phụ thuộc, chặn binding mới; không xóa release đang dùng hoặc cần rollback.
- *FR to Task Mapping:* 45 task (`ADP-API-001..009`, `ADP-UI-001..006`, `ADP-BL-001..010`, `ADP-UT-001..010`, `ADP-MT-001..010`).

#### Quy tắc nghiệp vụ (`ADP-BR-01`..`ADP-BR-09`)
- **`ADP-BR-01` (Release Identity):** `AdapterCode` duy nhất platform; `Version` duy nhất theo `AdapterId`; Published release immutable.
- **`ADP-BR-02` (Compatibility):** Chỉ binding mới với release `Published` và model/firmware xác minh; mỗi AP có 1 binding `Active`.
- **`ADP-BR-03` (Capability Gating):** Core check capability trước khi gọi; `Unsupported`/`Unknown` trả `NOT_SUPPORTED` hoặc `NEEDS_REVIEW`, không giả lập thành công.
- **`ADP-BR-04` (Invocation Contract):** `RequestId`/idempotency key ổn định; phân biệt 4 outcome: `Success`, `Failed`, `Unknown`, `Accepted` (`Accepted` ≠ thành công).
- **`ADP-BR-05` (Error Taxonomy):** Chuẩn lỗi: `VALIDATION`, `AUTH_FAILED`, `NOT_SUPPORTED`, `UNREACHABLE`, `RATE_LIMIT`, `TIMEOUT`, `CONFLICT`, `VENDOR_ERROR`; chỉ retry lỗi retryable có giới hạn.
- **`ADP-BR-06` (Event Validation):** Không tin `tenantId` từ payload thô, phải resolve từ profile/binding xác minh; dedupe theo `source + eventId`.
- **`ADP-BR-07` (Secrets):** Schema chỉ lưu tham chiếu `SecretRef`; giải mã chỉ ở runtime; không lộ ra log/UI/event/SDK response.
- **`ADP-BR-08` (Rollback Safety):** Chỉ rollback khi contract & config tương thích; đối soát thiết bị trước khi kết luận khôi phục.
- **`ADP-BR-09` (Release Evidence):** Mọi vendor/model/firmware cụ thể phải qua contract test & lab test; SDK runtime/signing/sandbox chốt ở `SDS`.

#### Luồng nghiệp vụ (`ADP-FL-01`..`ADP-FL-03`)
- **`ADP-FL-01` (Publish Release — PA, Developer):** Nộp manifest/artifact/checksum/evidence -> chạy bộ kiểm thử contract -> `PA` Publish khóa bất biến.
- **`ADP-FL-02` (Invoke Adapter — System, Adapter):** Core check capability & `requestId` -> Adapter thực thi với context tối thiểu & chuẩn hóa response -> Core lưu outcome (nếu `Unknown`/`Accepted` thì đối soát, timeout không retry mù).
- **`ADP-FL-03` (Upgrade Binding — NO):** Chọn release mới & diff capability -> chạy validate & snapshot binding cũ -> chuyển binding & theo dõi health (rollback nếu tương thích hoặc tạo incident đối soát).

#### Mô hình dữ liệu & Wireframe
- **`01. Adapter`:** `AdapterId`, `VendorId`, `AdapterCode` (Unique), `Name`, `Owner`.
- **`02. AdapterRelease`:** `ReleaseId`, `AdapterId`, `Version` (unique per AdapterId), `SDKVersion`, `ArtifactRef`, `Checksum`, `Manifest` (`JSON`), `Evidence` (`JSON`), `Status` (`Draft/Published/Deprecated/Retired`).
- **`03. ReleaseCompatibility`:** `ReleaseId`, `ModelId`, `FirmwareConstraint`, `Support` (`Verified/Unknown/Unsupported`).
- **`04. AdapterBinding`:** `BindingId`, `TenantId`, `APId` (unique Active), `ReleaseId`, `ConnectionProfileId`, `ExternalDeviceId`, `EffectiveCapabilities` (`JSON`), `Status` (`Pending/Active/Retired`).
- **Wireframe:** *I. Adapter Registry*; *II. Release detail*; *III. Mobile View*.

---

### 2.8. `20261208-FL_SRS-PRV-v1.0.xlsx` — Provisioning và đồng bộ thiết bị (`PRV`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-PRV-v1.0.xlsx` (`WMP_SRS_Feature_PRV`, Module: *Device Provisioning*, Code: `PRV`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (70r), `6. Business Rules` (12r), `7. Business Flows` (50r), `8. Data Definition` (40r), `9. Wireframe` (26r).
- **Menu Position:** `WMP > Hạ tầng > Provisioning` | **Related Features:** `AP, ADP, CAT, PORT, POL, SES`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Đăng ký kết nối (`ConnectionProfile`), discovery, triển khai cấu hình (`ProvisionJob`), đối soát `Desired` vs `Observed`, rollback/deprovision, health/alerts và xoay vòng secret. *Out of scope:* Tự động cấu hình RF/routing ngoài capability, quản trị thiết bị bên ngoài.
- **Tác nhân (Confirm: `TBD`):** `TA` (Connection Profiles, Secret Rotation), `NO` (điều phối provisioning, discovery, retry, reconcile, rollback), `Adapter`, `System`.

#### Yêu cầu chức năng (`PRV-FR-01`..`PRV-FR-11`)
- **`PRV-FR-01` (TA, NO):** Tạo `ConnectionProfile` theo tenant/vendor/mode (`Direct/Controller/Cloud/RADIUS`), endpoint, thông số và `SecretRef` mã hóa.
- **`PRV-FR-02` (NO, Adapter):** Kiểm tra kết nối (auth, endpoint, quyền tối thiểu, protocol/version, khả năng discovery), trả lỗi chuẩn `ADP`.
- **`PRV-FR-03` (NO, Adapter):** Khởi tạo job discovery lấy thiết bị/SSID quản lý, đối chiếu inventory, đưa candidate chưa xác minh vào review.
- **`PRV-FR-04` (NO):** Tạo *desired config* cho AP/SSID (portal URL, xác thực, walled garden, policy hỗ trợ), preview diff với *observed config*.
- **`PRV-FR-05` (NO, Adapter):** Chạy provisioning job bất đồng bộ với `IdempotencyKey`, khóa thao tác xung đột trên AP/SSID, ghi progress & `ExternalRef`.
- **`PRV-FR-06` (System, Adapter):** Đọc lại cấu hình/nhận event xác nhận; chỉ chuyển AP sang `Managed` khi yếu tố thiết yếu đúng.
- **`PRV-FR-07` (NO):** Theo dõi job (chi tiết từng bước, lỗi đã mask), retry có điều kiện, hủy khi chưa gửi hoặc theo capability.
- **`PRV-FR-08` (NO, System):** So sánh `Desired` vs `Observed`, phát hiện `drift` và `Stale`; đề xuất reapply hoặc chấp nhận observed.
- **`PRV-FR-09` (NO, Adapter):** Rollback snapshot cấu hình thuộc WMP hoặc gỡ portal/config đã triển khai, không đụng cấu hình ngoài phạm vi.
- **`PRV-FR-10` (NO, System):** Thu thập health/`LastObservedAt`, cảnh báo job fail, mất kết nối và drift.
- **`PRV-FR-11` (TA, NO):** Xoay vòng secret profile (`Secret Rotation`), validate trước kích hoạt, ghi audit, đánh giá binding phụ thuộc.
- *FR to Task Mapping:* 54 task (`PRV-API-001..011`, `PRV-UI-001..010`, `PRV-BL-001..011`, `PRV-UT-001..011`, `PRV-MT-001..011`).

#### Quy tắc nghiệp vụ (`PRV-BR-01`..`PRV-BR-10`)
- **`PRV-BR-01` (Profile Scope):** Profile thuộc 1 tenant; endpoint/protocol khớp manifest; cấm SSRF tới tài nguyên nội bộ trái phép.
- **`PRV-BR-02` (Job State):** `Queued -> Running -> Succeeded/Failed/Unknown/Cancelled` (`Accepted` hoặc timeout ≠ `Succeeded`).
- **`PRV-BR-03` (Exclusive Operation):** Mỗi AP/SSID không chạy 2 job thay đổi cấu hình đồng thời (lock có TTL + recovery).
- **`PRV-BR-04` (Idempotent Provision):** `IdempotencyKey` theo `tenant + AP/SSID + operation + desiredVersion`; `Unknown` phải reconcile trước retry.
- **`PRV-BR-05` (Desired Observed):** Tách bạch hoàn toàn `Desired` (WMP yêu cầu) và `Observed` (bằng chứng thiết bị), không ghi đè `Observed` bằng `Desired`.
- **`PRV-BR-06` (Config Ownership):** Chỉ sửa/gỡ field thuộc WMP đã định danh, lưu snapshot/diff trước apply.
- **`PRV-BR-07` (Verification):** Chỉ `Succeeded` khi readback/event đạt; nếu vendor không hỗ trợ readback, cần xác nhận thủ công có audit.
- **`PRV-BR-08` (Retry Policy):** Exponential backoff theo taxonomy `ADP`; lỗi auth/validation không tự retry.
- **`PRV-BR-09` (Health Freshness):** `LastObservedAt` UTC, ngưỡng stale theo profile; thiếu telemetry không ghi `Online`/`Offline` giả.
- **`PRV-BR-10` (Secret Handling):** Secret write-only trên UI, mã hóa at rest/in transit, log mask; rotate không hủy secret cũ trước khi validate thành công.

#### Luồng nghiệp vụ (`PRV-FL-01`..`PRV-FL-03`)
- **`PRV-FL-01` (Connect and Discover — NO):** Nhập endpoint/credential -> lưu `SecretRef` & validate -> chạy discovery job -> `NO` review candidate đối chiếu `CAT`/`AP`.
- **`PRV-FL-02` (Provision AP — NO, Adapter):** Xem diff `Desired/Observed` & capability -> tạo job `Queued`, khóa AP/SSID, gọi Adapter -> readback đạt chuyển `Succeeded` & AP `Managed`.
- **`PRV-FL-03` (Reconcile and Deprovision — NO, Adapter):** Đọc `Observed` -> chọn retry/rollback/gỡ -> chạy job chỉ sửa phần WMP sở hữu -> cập nhật health/lifecycle & đóng cảnh báo.

#### Mô hình dữ liệu & Wireframe
- **`01. ConnectionProfile`:** `ProfileId`, `TenantId`, `VendorId`, `Mode` (`Direct/Controller/Cloud/RADIUS`), `Endpoint`, `Config` (`JSON`, no secret), `SecretRef`, `Status` (`Draft/Validated/Failed/Disabled`), `LastValidatedAt` (UTC).
- **`02. ProvisionJob`:** `JobId`, `TenantId`, `APId`, `ProfileId`, `Operation` (`Discover/Provision/Reconcile/Rollback/Deprovision`), `IdempotencyKey` (unique per tenant), `Status`, `DesiredVersion`, `ExternalRef`, `Attempt`, `ErrorCode`, `CreatedAt`, `FinishedAt`.
- **`03. DeviceConfig`:** `ConfigId`, `TenantId`, `APId`, `SSIDMappingId`, `Version`, `Desired` (`JSON`), `Observed` (`JSON`), `ObservedAt` (UTC), `SnapshotRef`.
- **Wireframe:** *I. Provisioning jobs*; *II. Provision plan*; *III. Mobile View*.

---

### 2.9. `20261208-FL_SRS-PAG-v1.0.xlsx` — Thiết kế trang Marketing (`PAG`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-PAG-v1.0.xlsx` (`WMP_SRS_Feature_PAG`, Module: *Page Builder*, Code: `PAG`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (70r), `6. Business Rules` (12r), `7. Business Flows` (49r), `8. Data Definition` (42r), `9. Wireframe` (24r).
- **Menu Position:** `WMP > Marketing > Page Builder` | **Related Features:** `TEN, RBAC, CAM, PORT, AUTH, LEAD`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Tạo trang responsive theo component (`no-code`), quản lý nháp, phiên bản publish bất biến, template và media. *Out of scope:* Website hosting tùy ý, custom JavaScript không kiểm soát, CRM automation.
- **Tác nhân (Confirm: `TBD`):** `TA`, `ME` (tạo/sửa nháp, media, template), `MA` (preview, publish, restore, archive), `System`.

#### Yêu cầu chức năng (`PAG-FR-01`..`PAG-FR-11`)
- **`PAG-FR-01` (TA, ME, MA):** Xem/tìm page, lọc `Draft/Published/Archived`, preview thumbnail và phiên bản đang dùng.
- **`PAG-FR-02` (TA, ME):** Tạo page từ blank hoặc template (tên, locale, mô tả), sinh `PageVersion` nháp đầu tiên.
- **`PAG-FR-03` (ME, TA):** Thêm/sắp xếp/xóa component (`layout, text, image, video, button, form, consent, OTP/voucher, Connect WiFi`) trên canvas.
- **`PAG-FR-04` (ME, TA):** Cấu hình thuộc tính, style, responsive, validation input, `field key`, CTA action và dynamic variables theo schema.
- **`PAG-FR-05` (ME, TA):** Upload, tìm, chọn media (`MediaAsset`), sửa metadata; kiểm tra file type, size, quota và quyền.
- **`PAG-FR-06` (ME, TA):** Tạo `PageTemplate` từ draft hoặc clone từ template tenant/system sang draft mới.
- **`PAG-FR-07` (ME, TA):** Lưu nháp thủ công/tự lưu theo version; phát hiện xung đột chỉnh đồng thời, giữ bản server và cho tải lại.
- **`PAG-FR-08` (ME, MA, TA):** Preview desktop/mobile/captive browser theo locale với dữ liệu mô phỏng (sandbox, không ghi session/lead thật).
- **`PAG-FR-09` (MA, TA):** Validate component graph, asset, form, consent và flow xác thực; publish snapshot bất biến (không tự kích hoạt campaign).
- **`PAG-FR-10` (ME, MA, TA):** Xem lịch sử, clone `Published` version cũ thành draft mới, đối chiếu thay đổi.
- **`PAG-FR-11` (MA, TA):** Archive page khi không còn campaign active/scheduled tham chiếu; giữ toàn bộ published versions trong lịch sử.
- *FR to Task Mapping:* 54 task (`PAG-API-001..011`, `PAG-UI-001..011`, `PAG-BL-001..010`, `PAG-UT-001..011`, `PAG-MT-001..011`).

#### Quy tắc nghiệp vụ (`PAG-BR-01`..`PAG-BR-10`)
- **`PAG-BR-01` (Page Identity):** Tên page duy nhất theo tenant; `VersionNo` duy nhất theo `PageId`.
- **`PAG-BR-02` (Version Immutability):** Published version bất biến; sửa/restore tạo draft mới, không ghi đè snapshot mà `CAM` đang tham chiếu.
- **`PAG-BR-03` (Publish Validation):** Bắt buộc có Connect/CTA flow hợp lệ, schema đúng, asset tồn tại, field key không trùng, form/consent khớp `AUTH`/`LEAD`.
- **`PAG-BR-04` (No Arbitrary Code):** Chỉ component/attribute thuộc allowlist; sanitize HTML/URL; cấm script tùy ý; iframe/third-party chỉ khi được duyệt.
- **`PAG-BR-05` (Captive Compatibility):** Preview không bảo đảm mọi OS hỗ trợ; bắt buộc có fallback cho video/external link và test thiết bị thật trước rollout.
- **`PAG-BR-06` (Media References):** Asset tenant-scoped hoặc system asset đã công bố; không xóa asset đang được version/template tham chiếu.
- **`PAG-BR-07` (Consent Separation):** Checkbox marketing consent mặc định **không chọn**; tách riêng consent điều khoản truy cập và marketing consent.
- **`PAG-BR-08` (Permission):** `ME` sửa nháp, `MA`/`TA` publish/archive; publish không tự kích hoạt `CAM`.
- **`PAG-BR-09` (Concurrent Editing):** Save với `RowVersion`/ETag; xung đột cho reload hoặc lưu bản sao.
- **`PAG-BR-10` (Preview Isolation):** Preview không gọi authorize, không gửi OTP thật, không ghi lead/event production.

#### Luồng nghiệp vụ (`PAG-FL-01`..`PAG-FL-03`)
- **`PAG-FL-01` (Build and Save Draft — ME):** Chọn blank/template -> kéo thả component, cấu hình & chọn media (validate từng phần) -> preview mock data.
- **`PAG-FL-02` (Publish Version — MA):** Xem preview & validate tổng thể (schema/form/consent/CTA/media) -> xác nhận tạo snapshot `Published` bất biến -> sẵn sàng cho `CAM`.
- **`PAG-FL-03` (Restore or Archive — MA, ME):** Clone version cũ thành draft mới; hoặc `MA` kiểm tra tham chiếu `CAM` rồi archive page (giữ history).

#### Mô hình dữ liệu & Wireframe
- **`01. Page`:** `PageId`, `TenantId`, `Name` (unique per tenant), `Locale`, `Status` (`Draft/Published/Archived`), `Description`.
- **`02. PageVersion`:** `VersionId`, `TenantId`, `PageId`, `VersionNo` (unique `PageId+VersionNo`), `Status`, `ComponentTree` (`JSON`), `AssetRefs` (`Array`), `FormSchema` (`JSON`), `ConsentRefs` (`Array`), `PublishedAt` (UTC), `PublishedBy`, `RowVersion`.
- **`03. MediaAsset`:** `AssetId`, `TenantId` (nullable cho system asset), `StorageRef`, `MimeType`, `SizeBytes`, `Checksum`, `Status` (`Active/Archived`).
- **`04. PageTemplate`:** `TemplateId`, `TenantId` (nullable cho system template), `Name`, `SourceVersionId`, `Snapshot` (`JSON`), `Status`.
- **Wireframe:** *I. Page Library*; *II. Visual page builder* (palette, canvas mobile preview, properties, version history, media library); *III. Mobile View*.

---
### 2.10. `20261208-FL_SRS-CAM-v1.0.xlsx` — Quản lý chiến dịch Marketing (`CAM`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-CAM-v1.0.xlsx` (`WMP_SRS_Feature_CAM`, Module: *Campaign Management*, Code: `CAM`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (67r), `6. Business Rules` (12r), `7. Business Flows` (50r), `8. Data Definition` (41r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Marketing > Campaign` | **Related Features:** `PAG, AP, LOC, POL, AUTH, PORT, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Phân phối phiên bản Page theo AP, SSID, nhóm, Location và lịch hiệu lực, với cơ chế lựa chọn tất định (*deterministic resolution*). *Out of scope:* A/B testing, cá nhân hóa dựa trên profile nâng cao, quảng cáo bên thứ ba.
- **Tác nhân (Confirm: `TBD`):** `TA`, `ME` (tạo nháp, target, schedule, conflict preview, revision), `MA` (activate/schedule, default campaign, pause/resume/end), `System` (validation, runtime campaign resolver).

#### Yêu cầu chức năng (`CAM-FR-01`..`CAM-FR-11`)
- **`CAM-FR-01` (TA, ME, MA):** Xem/tìm chiến dịch theo trạng thái, thời gian, target, page version; lọc theo Location scope.
- **`CAM-FR-02` (ME, TA):** Tạo nháp gồm tên, `PageVersion` đã publish, `AuthConfigVersion`, `PolicyVersion`, `Priority` và target; hỗ trợ nhân bản.
- **`CAM-FR-03` (ME, TA):** Chọn target (`AllTenant`, `Location/subtree`, `AP Group`, `AP` và `SSIDFilter`); preview AP/SSID đủ điều kiện, phát hiện target rỗng/ngoài scope.
- **`CAM-FR-04` (ME, TA):** Cấu hình lịch `Always`, `Once`, lặp `Daily/Weekly/Yearly` theo IANA timezone, giờ bắt đầu/kết thúc, hiệu lực theo ngày.
- **`CAM-FR-05` (System):** Kiểm tra version đã publish, target, policy/auth, capability từng AP/SSID, lịch và xung đột; báo lỗi/cảnh báo trước activate.
- **`CAM-FR-06` (MA, TA):** Kích hoạt ngay hoặc theo lịch; tạo `CampaignRevision` active bất biến, ghi audit và hiển thị thời điểm hiệu lực tiếp theo.
- **`CAM-FR-07` (ME, MA, TA):** Mô phỏng lựa chọn campaign (`Conflict Preview`) tại 1 AP/SSID + timestamp, hiển thị candidate, priority, độ đặc hiệu target, lý do loại và kết quả chọn.
- **`CAM-FR-08` (MA, TA):** Cấu hình `Default Campaign` fallback cho tenant (luôn hiệu lực); không cho tắt fallback duy nhất khi portal đang enabled.
- **`CAM-FR-09` (System):** Tại mỗi portal request, chọn duy nhất 1 revision đủ điều kiện theo `tenant, AP, SSID, thời điểm, target, ưu tiên`; trả snapshot ID cho `PORT`.
- **`CAM-FR-10` (MA, TA):** Tạm dừng (`Paused`), tiếp tục (`Resume`, đánh giá lại lịch) hoặc kết thúc (`Ended`); không ảnh hưởng các phiên đã cấp quyền.
- **`CAM-FR-11` (ME, MA, TA):** Sửa campaign đang chạy bằng draft revision, preview rồi đổi pointer active atomically; lịch sử event giữ revision gốc.
- *FR to Task Mapping:* 51 task (`CAM-API-001..010`, `CAM-UI-001..009`, `CAM-BL-001..010`, `CAM-UT-001..011`, `CAM-MT-001..011`).

#### Quy tắc nghiệp vụ (`CAM-BR-01`..`CAM-BR-10`)
- **`CAM-BR-01` (Published Page Required):** Chỉ chọn `PageVersion` `Published` cùng tenant; pin cụ thể `PageVersionId`, `PolicyVersionId`, `AuthConfigVersionId` khi activate.
- **`CAM-BR-02` (Target Logic):** `Location subtree`, `Group`, `AP`, `AllTenant` kết hợp **OR**; `SSIDFilter` kết hợp **AND**; `AllTenant` yêu cầu toàn quyền location.
- **`CAM-BR-03` (Schedule Interval):** Khoảng nửa mở `[start, end)` chuyển sang **UTC** để so sánh; lặp năm ngày `29/02` bỏ qua năm không nhuận; lịch qua đêm kết thúc ngày kế tiếp.
- **`CAM-BR-04` (DST Handling):** Giờ không tồn tại khi DST -> bỏ occurrence và cảnh báo; giờ lặp -> lấy offset sớm cho `start`, offset muộn cho `end`.
- **`CAM-BR-05` (Deterministic Priority):** Thứ tự chọn: `Priority` cao hơn -> độ đặc hiệu `AP > Group > Location (node sâu hơn ưu tiên) > AllTenant` -> `ActivatedAt` mới hơn -> `CampaignId` tăng dần (cảnh báo tie).
- **`CAM-BR-06` (Fallback):** Không có candidate hợp lệ -> dùng Default Campaign; nếu fallback cũng lỗi -> `PORT` báo lỗi an toàn, không cấp quyền.
- **`CAM-BR-07` (Activation Lifecycle):** `Draft -> Scheduled/Active -> Paused/Ended/Archived`; effective state tính theo lịch & revision; mỗi campaign chỉ có 1 active revision.
- **`CAM-BR-08` (Capability Check):** Activate yêu cầu mọi target AP đủ capability thiết yếu của `AUTH`/`POL`; runtime tự loại candidate không còn tương thích.
- **`CAM-BR-09` (Existing Journey):** `PortalAttempt` pin revision đến khi hoàn tất/hết hạn; pause/end không đổi session đang chạy.
- **`CAM-BR-10` (No Overlap Ambiguity):** Resolver luôn trả duy nhất 1 campaign hoặc lỗi `no eligible`; Conflict Preview và runtime dùng chung logic.

#### Luồng nghiệp vụ (`CAM-FL-01`..`CAM-FL-03`)
- **`CAM-FL-01` (Create and Activate Campaign — ME, MA):** `ME` chọn page/policy/auth, target & lịch -> preview xung đột/capability -> `MA` xác nhận activate atomically.
- **`CAM-FL-02` (Resolve Portal Campaign — System):** `PORT` gửi attempt -> lọc candidate match lịch UTC & capability -> xếp hạng theo priority/specificity/tie rule -> trả snapshot (hoặc Default / lỗi an toàn).
- **`CAM-FL-03` (Change Running Campaign — ME, MA):** `ME` clone revision đang chạy thành nháp -> `MA` activate đổi pointer atomically hoặc pause/end.

#### Mô hình dữ liệu & Wireframe
- **`01. Campaign`:** `CampaignId`, `TenantId`, `Name` (unique per tenant), `IsDefault`, `Status` (`Draft/Scheduled/Active/Paused/Ended/Archived`), `ActiveRevisionId`.
- **`02. CampaignRevision`:** `RevisionId`, `TenantId`, `CampaignId`, `RevisionNo` (unique per CampaignId), `PageVersionId`, `PolicyVersionId`, `AuthConfigVersionId`, `Priority`, `ActivatedAt` (UTC), `Status` (`Draft/Published/Superseded`).
- **`03. CampaignTarget`:** `TargetId`, `TenantId`, `RevisionId`, `TargetType` (`AllTenant/Location/Group/AP`), `TargetRef`, `SSIDFilter` (`Array`).
- **`04. CampaignSchedule`:** `ScheduleId`, `RevisionId`, `TenantId`, `Type` (`Always/Once/Daily/Weekly/Yearly`), `TimeZone` (IANA), `StartLocal`, `EndLocal`, `Recurrence` (`JSON`).
- **Wireframe:** *I. Campaign Management*; *II. Campaign editor* (có ô Conflict preview); *III. Mobile View*.

---

### 2.11. `20261208-FL_SRS-PORT-v1.0.xlsx` — Captive Portal (`PORT`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-PORT-v1.0.xlsx` (`WMP_SRS_Feature_PORT`, Module: *Captive Portal*, Code: `PORT`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (59r), `6. Business Rules` (11r), `7. Business Flows` (50r), `8. Data Definition` (31r), `9. Wireframe` (26r).
- **Menu Position:** `WMP > Hạ tầng > Portal diagnostics. Guest Portal` | **Related Features:** `TEN, AP, PRV, CAM, PAG, AUTH, POL, SES, LEAD, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Điều phối portal runtime, phân phối nội dung và phối hợp xác thực/cấp quyền mạng an toàn (Portal Entry, Create Attempt, Render Marketing Page, Campaign Resolution, Form & Consent, Authorize Access, Connection Result, Attempt Resume/Expiry, Event Tracking, Diagnostics). *Out of scope:* Quản lý IP routing/DHCP/DNS ngoài Adapter; không bảo đảm captive browser hỗ trợ mọi tính năng web.
- **Tác nhân (Confirm: `TBD`):** `Guest`, `Adapter`, `System`, `NO` (Portal Diagnostics).

#### Yêu cầu chức năng (`PORT-FR-01`..`PORT-FR-10`)
- **`PORT-FR-01` (Guest, Adapter):** Tiếp nhận redirect từ mạng kèm vendor context; kiểm tra chữ ký/token/nonce hoặc xác minh qua Adapter; resolve tenant/AP/SSID.
- **`PORT-FR-02` (System):** Tạo `PortalAttempt` ID/token ngắn hạn gắn `verified binding`, `ClientRef` và snapshot (`campaign/page/policy/auth`); chống replay, không tin `tenantId` từ URL.
- **`PORT-FR-03` (Guest, System):** Render published snapshot responsive, branding/locale và asset đã duyệt; hỗ trợ fallback nhẹ cho captive browser, tuyệt đối không chạy nháp.
- **`PORT-FR-04` (System):** Gọi `CAM` resolver theo AP/SSID/time (fallback về Default Campaign; nếu thiếu trả lỗi an toàn).
- **`PORT-FR-05` (Guest, System):** Hiển thị field/consent theo snapshot, validate ở server, chuyển dữ liệu sang `AUTH`/`LEAD` theo đúng mục đích.
- **`PORT-FR-06` (Guest, System, Adapter):** Sau khi `AUTH` thành công và `POL` hợp lệ, gửi lệnh authorize idempotent qua `ADP`; `SES` tạo phiên `Pending` chờ xác nhận.
- **`PORT-FR-07` (Guest, System):** Hiển thị `Connecting`, `Connected` hoặc `Failed/Pending` đúng outcome thiết bị; redirect success URL đã allowlist hoặc trang xác nhận.
- **`PORT-FR-08` (Guest, System):** Cho phép reload/retry trên cùng attempt còn hạn mà không tạo trùng lead/session; hết hạn yêu cầu redirect mới đã xác minh.
- **`PORT-FR-09` (System):** Ghi `portal_started`, `page_viewed`, `CTA_clicked`, `form_submitted`, `auth_result`, `authorize_result` kèm `EventId` & snapshot IDs; phân biệt source `Client`/`Server`/`Adapter`.
- **`PORT-FR-10` (NO):** Tra cứu attempt theo `CorrelationId`, thời gian, AP, trạng thái, campaign và mã lỗi đã mask (không lộ token/OTP/PII thô).
- *FR to Task Mapping:* 45 task (`PORT-API-001..010`, `PORT-UI-001..005`, `PORT-BL-001..009`, `PORT-UT-001..010`, `PORT-MT-001..010` — lưu ý `PORT-FR-10` không có `BL`).

#### Quy tắc nghiệp vụ (`PORT-BR-01`..`PORT-BR-09`)
- **`PORT-BR-01` (Verified Entry):** Tenant/AP/SSID lấy từ binding và chứng cứ trusted vendor (không tin query params); không xác minh được thì **fail closed**, không authorize.
- **`PORT-BR-02` (Attempt Token):** Token ngẫu nhiên/ký gắn ràng buộc attempt/binding/client context, có TTL và chống replay; không chứa PII/secret trong URL/log.
- **`PORT-BR-03` (Snapshot Pinning):** Attempt pin revision và page/policy/auth đến hết hạn (trừ khi tenant/AP/security bị revoke); không render nháp.
- **`PORT-BR-04` (Access Separation):** Hiển thị trang hoặc submit form ≠ có Internet; chỉ báo `Connected` khi Adapter xác nhận authorize.
- **`PORT-BR-05` (Idempotency):** Cùng `AttemptId` + operation key không sinh nhiều authorize/session/lead; client reload không nhân đôi `page_viewed` cùng `EventId`.
- **`PORT-BR-06` (Safe Redirect):** Success URL dùng HTTPS hoặc destination thuộc allowlist; chống Open Redirect; không tải asset ngoài walled garden chưa kiểm chứng.
- **`PORT-BR-07` (Error Fallback):** Thiếu thông tin, lỗi trang, policy unsupported hoặc Adapter unreachable -> thông báo lỗi an toàn, không bypass kiểm soát truy cập.
- **`PORT-BR-08` (Data Minimization):** Chỉ thu trường theo schema/consent; không lưu OTP/password/full redirect token trong event; marketing consent không bắt buộc.
- **`PORT-BR-09` (Event Semantics):** `page_viewed` chỉ ghi khi có tín hiệu render từ client (server render response không tự tính là view); client event không chứa dữ liệu form thô.

#### Luồng nghiệp vụ (`PORT-FL-01`..`PORT-FL-03`)
- **`PORT-FL-01` (Open Captive Portal — Guest, Adapter):** Khách kết nối SSID -> mạng redirect kèm context -> Portal verify nguồn, resolve tenant/binding -> gọi `CAM` pin snapshot & tạo attempt token -> render page & ghi `page_viewed`. *Ngoại lệ:* context giả/hết hạn (từ chối), thiếu campaign/fallback (trang lỗi an toàn).
- **`PORT-FL-02` (Authenticate and Connect — Guest, System):** Guest submit form/xác thực -> server validate, ghi consent & gọi `AUTH` -> `POL` resolve policy -> gọi `ADP` authorize với key -> Adapter xác nhận -> `SES` `Active` & mở trang thành công. *Ngoại lệ:* auth fail (không authorize), timeout (`Pending/Unknown`, đối soát), policy unsupported (từ chối).
- **`PORT-FL-03` (Resume or Diagnose — Guest, NO):** Guest reload (validate token, lấy trạng thái, không cấp lại trùng) hoặc `NO` tra `CorrelationId` xem timeline đã mask.

#### Mô hình dữ liệu & Wireframe
- **`01. PortalAttempt`:** `AttemptId`, `TenantId`, `APId`, `SSIDMappingId`, `BindingId`, `ClientRef`, `CampaignRevisionId`, `PageVersionId`, `AuthConfigVersionId`, `PolicyVersionId`, `TokenHash` (Unique), `Status` (`Started/Rendered/AuthPending/Authorized/Failed/Expired`), `ExpiresAt` (UTC), `CorrelationId`, `CreatedAt` (UTC).
- **`02. PortalEvent`:** `EventId`, `TenantId`, `AttemptId`, `Type` (`portal_started/page_viewed/CTA_clicked/form_submitted/auth_result/authorize_result`), `OccurredAt` (UTC), `ReceivedAt` (UTC), `Source` (`Client/Server/Adapter`), `SnapshotRefs` (`JSON`), `Payload` (`JSON`).
- **Wireframe:** *I. Portal diagnostics* (Attempt, AP/SSID, Campaign, Status, Timeline); *II. Guest mobile portal* (Logo/Welcome, Banner, Form, Điều khoản truy cập, Marketing consent optional, nút Connect WiFi, trạng thái Connecting/Connected/Error); *III. Mobile View*.

---

### 2.12. `20261208-FL_SRS-AUTH-v1.0.xlsx` — Xác thực khách truy cập (`AUTH`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-AUTH-v1.0.xlsx` (`WMP_SRS_Feature_AUTH`, Module: *Guest Authentication*, Code: `AUTH`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (14r), `5. Functional Requirements` (63r), `6. Business Rules` (11r), `7. Business Flows` (50r), `8. Data Definition` (56r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Thiết lập > Guest Authentication` | **Related Features:** `PORT, CAM, PAG, POL, SES, LEAD, ADP`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Cấu hình và thực hiện các phương thức xác thực khách WiFi (`ClickThrough`, `Form`, `OTP`, `Voucher`, `Returning Guest`), tách biệt khỏi bước cấp quyền mạng. *Out of scope:* Xác thực quản trị `RBAC`, mạng AAA chuyên biệt ngoài hợp đồng Adapter.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO` (cấu hình, publish, quản lý voucher), `MA` (duyệt nội dung/consent theo quyền — *lưu ý: sheet 4 ghi mô tả kế thừa từ SL_SRS*), `Guest`, `System`.

#### Yêu cầu chức năng (`AUTH-FR-01`..`AUTH-FR-10`)
- **`AUTH-FR-01` (TA, NO):** Tạo cấu hình versioned theo tenant (`ClickThrough`, `Form`, `OTP`, `Voucher`), field schema, giới hạn thử và điều khoản.
- **`AUTH-FR-02` (TA, NO):** Validate schema, consent refs, OTP provider/voucher constraints và compatibility; publish version bất biến cho `CAM`.
- **`AUTH-FR-03` (Guest, System):** *Click-through:* Cho khách xác nhận điều khoản truy cập, ghi evidence và trả `AuthSuccess` (không đòi PII không cần thiết).
- **`AUTH-FR-04` (Guest, System):** *Form:* Validate field bắt buộc, định dạng, consent; phân biệt form tự khai (`SelfDeclared`) với danh tính đã xác minh.
- **`AUTH-FR-05` (Guest, System):** *OTP Request:* Chuẩn hóa email/SĐT, áp rate limit, tạo challenge và gửi qua provider; thông báo chung không tiết lộ danh tính tồn tại.
- **`AUTH-FR-06` (Guest, System):** *OTP Verification:* Kiểm tra challenge gắn attempt/đích, hạn dùng, số lần thử; tiêu thụ 1 lần và ghi contact đã xác minh theo consent.
- **`AUTH-FR-07` (TA, NO):** Tạo lô voucher ngẫu nhiên, hiệu lực, `MaxUses`, scope và trạng thái; export theo quyền, revoke và xem lượt dùng.
- **`AUTH-FR-08` (Guest, System):** *Redeem Voucher:* Kiểm tra tenant/scope/hạn, giữ lượt dùng atomically (`Reserved`), commit khi cấp quyền mạng thành công hoặc release khi thất bại xác định.
- **`AUTH-FR-09` (Guest, System):** *Returning Guest:* Cho phép đăng nhập lại nếu có token nhận diện hợp lệ, đúng tenant/scope, còn consent & policy (không dùng MAC làm danh tính người chắc chắn).
- **`AUTH-FR-10` (System):** Trả kết quả chuẩn (`Success/Failed/Pending/Expired`) kèm `AuthAttemptId`, `Method`, `Assurance`, `EvidenceRef`; việc gọi `POL`/`ADP` do `PORT` điều phối riêng.
- *FR to Task Mapping:* 48 task (`AUTH-API-001..010`, `AUTH-UI-001..008`, `AUTH-BL-001..010`, `AUTH-UT-001..010`, `AUTH-MT-001..010`).

#### Quy tắc nghiệp vụ (`AUTH-BR-01`..`AUTH-BR-09`)
- **`AUTH-BR-01` (Auth Config Version):** Published immutable, `CAM` pin version; method/provider chưa validate không được publish.
- **`AUTH-BR-02` (Attempt Binding):** Auth attempt gắn `PortalAttemptId`, tenant và method; không dùng chéo tenant/attempt.
- **`AUTH-BR-03` (Click-through Assurance):** Click-through chỉ là `AcceptedTerms`; form tự khai chỉ là `SelfDeclared`, không đánh dấu `Verified`.
- **`AUTH-BR-04` (OTP Security):** OTP lưu `CodeHash`, có TTL, giới hạn thử/resend, dùng 1 lần; resend vô hiệu mã cũ; không ghi OTP vào log.
- **`AUTH-BR-05` (Rate Limit):** Giới hạn theo tenant, attempt, contact và client/IP; lỗi chung chống enumeration; hiển thị cooldown.
- **`AUTH-BR-06` (Voucher Capacity):** Check lượt dùng atomically; reservation có TTL & idempotency key; nếu authorize `Unknown` giữ `Reserved` chờ đối soát, không hoàn lượt mù.
- **`AUTH-BR-07` (Voucher Scope):** Chỉ dùng trong tenant, target và khoảng thời gian cấu hình; không xóa lịch sử redemption.
- **`AUTH-BR-08` (Returning Identity):** Chỉ liên kết deterministic qua verified contact/token đã consent; MAC ngẫu nhiên không xác nhận khách quay lại.
- **`AUTH-BR-09` (Consent Purpose):** Tách điều khoản truy cập và marketing consent; từ chối marketing không từ chối WiFi.

#### Luồng nghiệp vụ (`AUTH-FL-01`..`AUTH-FL-03`)
- **`AUTH-FL-01` (Configure Authentication — TA, NO):** Chọn method/schema/terms/limits -> validate OTP provider hoặc voucher -> Publish version bất biến.
- **`AUTH-FL-02` (Verify OTP — Guest):** Nhập contact (normalize, rate limit, gửi challenge) -> nhập OTP -> kiểm tra hash/hạn/attempt/retry -> consume atomically, trả `Success` (`VerifiedContact`).
- **`AUTH-FL-03` (Redeem Voucher — Guest, System):** Nhập code -> check hash/scope/capacity -> reserve lượt (`Reserved`) & trả auth success -> `PORT`/`SES` báo outcome để `Committed` hoặc `Released` *(Unknown -> giữ pending đối soát)*.

#### Mô hình dữ liệu & Wireframe
- **`01. AuthConfigVersion`:** `AuthConfigVersionId`, `TenantId`, `ConfigId`, `VersionNo` (unique `ConfigId+Version`), `Method` (`ClickThrough/Form/OTP/Voucher`), `FormSchema`, `TermsVersionId`, `Limits`, `ProviderRef`, `Status` (`Draft/Published/Retired`).
- **`02. AuthAttempt`:** `AuthAttemptId`, `TenantId`, `AttemptId`, `AuthConfigVersionId`, `Method`, `Status` (`Pending/Success/Failed/Expired`), `Assurance` (`AcceptedTerms/SelfDeclared/VerifiedContact/Voucher`), `EvidenceRef`, `OccurredAt` (UTC).
- **`03. OTPChallenge`:** `ChallengeId`, `AuthAttemptId`, `TenantId`, `ContactRef` (encrypted), `CodeHash`, `ExpiresAt` (UTC), `Attempts`, `Status` (`Pending/Consumed/Expired/Revoked`).
- **`04. Voucher`:** `VoucherId`, `TenantId`, `CodeHash` (unique per tenant), `BatchId`, `ValidFrom`, `ValidUntil`, `MaxUses`, `Scope` (`JSON`), `Status` (`Active/Revoked/Expired`).
- **`05. VoucherRedemption`:** `RedemptionId`, `TenantId`, `VoucherId`, `AttemptId` (unique `Voucher+Attempt`), `Status` (`Reserved/Committed/Released/Unknown`), `ReservedAt`, `ExpiresAt`.
- **Wireframe:** *I. Guest Authentication*; *II. Auth / Voucher configuration*; *III. Mobile View*.

---

### 2.13. `20261208-FL_SRS-POL-v1.0.xlsx` — Quản lý chính sách truy cập (`POL`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-POL-v1.0.xlsx` (`WMP_SRS_Feature_POL`, Module: *Access Policy Management*, Code: `POL`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (13r), `5. Functional Requirements` (60r), `6. Business Rules` (11r), `7. Business Flows` (49r), `8. Data Definition` (37r), `9. Wireframe` (28r).
- **Menu Position:** `WMP > Thiết lập > Access Policy` | **Related Features:** `AP, ADP, PRV, CAM, AUTH, PORT, SES`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Quản lý `AccessPolicy` versioned, quy tắc truy cập trước/sau xác thực (`WalledGarden`, `Allowlist/Blocklist`) và capability gating. *Out of scope:* Firewall/routing/QoS ngoài capability thiết bị.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO`, `System`, `Adapter`.

#### Yêu cầu chức năng (`POL-FR-01`..`POL-FR-10`)
- **`POL-FR-01` (TA, NO):** Xem/tìm policy theo tên, trạng thái, số campaign tham chiếu và capability yêu cầu.
- **`POL-FR-02` (TA, NO):** Tạo draft gồm `SessionTimeoutSec`, `IdleTimeoutSec`, `UpKbps`, `DownKbps`, `TrafficQuotaBytes`, `ConcurrentLimit` và `ExpiryAction`.
- **`POL-FR-03` (System):** Validate đơn vị, khoảng giá trị, tổ hợp điều kiện và capability; trả lỗi field-level, phân biệt rõ `null` và `0`.
- **`POL-FR-04` (TA, NO):** Quản lý danh sách hostname/URL `WalledGarden` trước xác thực; preview và kiểm tra tương thích Adapter.
- **`POL-FR-05` (TA, NO):** Quản lý `Allowlist`/`Blocklist` theo `VerifiedContact` hoặc `SourceClientRef`, target, lý do, thời hạn (`Blocklist` ưu tiên khi xung đột).
- **`POL-FR-06` (TA, NO):** Publish `PolicyVersion` bất biến cho `CAM` chọn; hiển thị AP không hỗ trợ trước khi áp dụng.
- **`POL-FR-07` (System):** Resolve policy hiệu lực theo campaign policy, tenant/AP/SSID, auth result, client ref và thời điểm; kiểm tra block/allow & capability, trả deny hoặc snapshot.
- **`POL-FR-08` (NO, System, Adapter):** Đổi policy cho session đang `Active`: validate capability, gửi lệnh qua `SES`, chỉ cập nhật effective policy sau khi thiết bị xác nhận.
- **`POL-FR-09` (System, Adapter):** Theo dõi các giới hạn (thời gian, lưu lượng, đồng thời) bằng capability/counter xác nhận và kích hoạt `Disconnect`/`RequireReauth`.
- **`POL-FR-10` (TA, NO):** Retire `PolicyVersion` không còn campaign active/scheduled tham chiếu; giữ lịch sử session.
- *FR to Task Mapping:* 45 task (`POL-API-001..009`, `POL-UI-001..007`, `POL-BL-001..009`, `POL-UT-001..010`, `POL-MT-001..010` — lưu ý `POL-FR-03` & `POL-FR-09` không có `UI`, `POL-FR-03` không có `API`).

#### Quy tắc nghiệp vụ (`POL-BR-01`..`POL-BR-09`)
- **`POL-BR-01` (Policy Version):** Published immutable; `CAM` & `SES` pin `PolicyVersionId`; sửa tạo draft mới.
- **`POL-BR-02` (Units and Values):** Timeout (giây), bandwidth (`kbps`), quota (`bytes`), concurrent count là số nguyên dương (`null` = không giới hạn nếu cho phép; không dùng `0` thay `null`).
- **`POL-BR-03` (Capability Required):** Không bỏ qua âm thầm giới hạn bắt buộc; nếu `Unsupported`/`Unknown`, chặn apply/activate và báo field/AP không hỗ trợ.
- **`POL-BR-04` (Block Precedence):** `Blocklist` active luôn thắng -> deny; `Allowlist` chỉ miễn bước auth nếu cấu hình rõ, vẫn qua validation tenant/AP/blocklist.
- **`POL-BR-05` (Scope and Expiry):** Entry cùng tenant, match target và khoảng `[ValidFrom, ValidUntil)`; có `IdentifierType/Source`, không coi MAC là con người.
- **`POL-BR-06` (Session Policy Change):** Active session giữ snapshot cũ tới khi thiết bị xác nhận lệnh mới (`Pending`/`Unknown` chưa hiệu lực).
- **`POL-BR-07` (Walled Garden Safety):** Chỉ hostname/URL hợp lệ, không wildcard rộng chưa duyệt; không cấp quyền Internet chung qua pre-auth whitelist.
- **`POL-BR-08` (Limit Evidence):** Hết quota chỉ kết luận từ counter tin cậy và xử lý reset/wrap; enforcement thực tế thuộc Adapter/vendor.
- **`POL-BR-09` (No Destructive Delete):** Retire không xóa lịch sử; chặn retire nếu còn campaign active/scheduled dùng.

#### Luồng nghiệp vụ (`POL-FL-01`..`POL-FL-03`)
- **`POL-FL-01` (Create and Publish Policy — NO):** Nhập giới hạn & `WalledGarden`/list -> validate đơn vị & capability -> Publish version.
- **`POL-FL-02` (Resolve Policy — System):** `PORT` yêu cầu authorize -> check `Blocklist` trước `Allowlist`, kiểm tra tenant/AP/capability -> trả deny hoặc effective policy cho `ADP`.
- **`POL-FL-03` (Change Session Policy — NO):** Chọn published version mới -> preview diff/capability -> `SES` gửi lệnh idempotent (`Pending`) -> Adapter xác nhận mới đổi effective policy.

#### Mô hình dữ liệu & Wireframe
- **`01. AccessPolicy`:** `PolicyId`, `TenantId`, `Name` (unique per tenant), `Status` (`Active/Archived`).
- **`02. PolicyVersion`:** `PolicyVersionId`, `TenantId`, `PolicyId`, `VersionNo` (unique `PolicyId+Version`), `SessionTimeoutSec`, `IdleTimeoutSec`, `UpKbps`, `DownKbps`, `TrafficQuotaBytes`, `ConcurrentLimit`, `ExpiryAction` (`Disconnect/RequireReauth`), `WalledGarden` (`Array`), `RequiredCapabilities` (`Array`), `Status` (`Draft/Published/Retired`).
- **`03. AccessListEntry`:** `EntryId`, `TenantId`, `ListType` (`Allow/Block`), `IdentifierType` (`VerifiedContact/SourceClientRef`), `IdentifierRef`, `TargetScope` (`JSON`), `ValidFrom`, `ValidUntil`, `Reason`, `Status` (`Active/Revoked`).
- **Wireframe:** *I. Access Policy*; *II. Policy editor*; *III. Mobile View*.

---
### 2.14. `20261208-FL_SRS-SES-v1.0.xlsx` — Quản lý phiên truy cập (`SES`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-SES-v1.0.xlsx` (`WMP_SRS_Feature_SES`, Module: *Session Management*, Code: `SES`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (14r), `5. Functional Requirements` (59r), `6. Business Rules` (11r), `7. Business Flows` (50r), `8. Data Definition` (49r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Vận hành > Sessions` | **Related Features:** `PORT, AUTH, POL, AP, ADP, PRV, LEAD, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Theo dõi vòng đời phiên mạng, điều khiển phiên (`Disconnect`, `ApplyPolicy`, `Block Client`) qua Adapter, đối soát `Missing/Stale/Orphan/Unknown`, tiếp nhận Accounting và lưu lịch sử. *Out of scope:* Packet capture, đọc nội dung truy cập, quản trị lưu lượng ngoài capability.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO` (xem & điều khiển phiên, đối soát), `AN` (chỉ xem danh sách/chi tiết mask), `System`, `Adapter`.

#### Yêu cầu chức năng (`SES-FR-01`..`SES-FR-10`)
- **`SES-FR-01` (TA, NO, AN):** Hiển thị danh sách phiên theo scope, AP/SSID/Location, trạng thái, thời gian, method, campaign, duration, traffic (nếu có); tìm theo `SessionId` & `ClientRef` đã mask.
- **`SES-FR-02` (System):** Tạo phiên `Pending` khi `PORT` gửi authorize với `AttemptId` & idempotency key, liên kết snapshot `auth`/`policy`/`campaign`.
- **`SES-FR-03` (Adapter, System):** Nhận authorize confirmation hoặc `Start` event đã xác minh, đối chiếu `ExternalSessionId`, chuyển `Active` và ghi `StartedAt` từ bằng chứng nguồn.
- **`SES-FR-04` (TA, NO, AN):** Xem timeline, policy version hiệu lực, traffic counter, `LastObservedAt`, `Assurance`, thao tác & lỗi đã mask (chỉ `NO`/`TA` điều khiển).
- **`SES-FR-05` (NO, TA):** Chọn 1 hoặc nhiều phiên, xem tác động, xác nhận và gửi lệnh `Disconnect` idempotent; hiển thị outcome từng phiên.
- **`SES-FR-06` (NO, TA):** Đổi policy cho phiên `Active` (`ApplyPolicy`) qua `POL`/`ADP`; hiển thị tách biệt *desired* vs *effective* tới khi xác nhận.
- **`SES-FR-07` (NO, TA):** Tạo `Blocklist` entry theo `POL` kèm lý do/scope/hạn và tùy chọn ngắt phiên hiện tại (không ngắt ngầm ngoài scope).
- **`SES-FR-08` (System, Adapter, NO):** Đồng bộ danh sách session/telemetry từ Adapter, phát hiện phiên `missing`, `stale`, `orphan`, `unknown`; đối soát bằng external ID & thời gian.
- **`SES-FR-09` (Adapter, System):** Nhận `Start`/`Update`/`Stop` và byte counters, dedupe, xử lý out-of-order, counter reset/wrap; ghi `N/A` nếu thiếu dữ liệu.
- **`SES-FR-10` (System):** Khi nhận `Stop` xác minh hoặc `Disconnect` confirmed -> chuyển `Ended`, ghi `EndReason`/`EndedAt`; giữ lịch sử theo retention, không xóa khi AP retire.
- *FR to Task Mapping:* 46 task (`SES-API-001..010`, `SES-UI-001..006`, `SES-BL-001..008`, `SES-UT-001..010`, `SES-MT-001..010`).

#### Quy tắc nghiệp vụ (`SES-BR-01`..`SES-BR-09`)
- **`SES-BR-01` (Session Identity):** `SessionId` nội bộ duy nhất; `ExternalSessionId` duy nhất theo `BindingId + generation/start ref`; 1 `AttemptId` chỉ tạo 1 session authorize logic.
- **`SES-BR-02` (State Machine):** `Pending -> Active -> Ended` hoặc `Failed`. `ObservationState` (`Fresh/Stale/Unknown`) tách riêng, không tự suy luận `Ended` khi thiếu event.
- **`SES-BR-03` (Confirmed Disconnect):** Chỉ `Ended` khi vendor xác nhận ngắt/stop hoặc đối soát có bằng chứng; timeout = `Unknown`.
- **`SES-BR-04` (Access Scope):** Chỉ `TA`/`NO` có `session.control` tại Location mới được điều khiển; `AN` chỉ xem aggregate/masked.
- **`SES-BR-05` (Command Idempotency):** Cùng `session + operation + key` không lặp side effect; `Ended` thì disconnect trả trạng thái hiện tại, apply policy bị từ chối.
- **`SES-BR-06` (Event Ordering):** Dedupe theo `source + eventId`; `Update` cũ không đảo trạng thái hay ghi đè counter mới; `Stop` xác minh ưu tiên đúng generation.
- **`SES-BR-07` (Traffic Delta):** Tính delta từ counter monotonic cùng generation; reset/wrap dùng marker/capability, không cộng delta âm; thiếu counter hiển thị `N/A`.
- **`SES-BR-08` (Duration):** `Ended`: `max(0, EndedAt - StartedAt)` UTC; `Active`: `now - StartedAt` nếu `Fresh`; `Unknown/Stale` hiển thị `LastObservedAt`.
- **`SES-BR-09` (Policy Snapshot):** `EffectivePolicyVersionId` chỉ đổi sau `ApplyPolicy` confirmed; session không tự đổi khi campaign bị chỉnh sửa.

#### Luồng nghiệp vụ (`SES-FL-01`..`SES-FL-03`)
- **`SES-FL-01` (Session Start and Accounting — System, Adapter):** `PORT` gửi authorize -> tạo `Pending` & `SessionCommand` -> nhận confirm/`Start` -> `Active` -> nhận `Update` counters *(timeout/Accepted -> `Pending/Unknown`; event không match -> `Quarantined`)*.
- **`SES-FL-02` (Disconnect or Block — NO):** Xem tác động & nhập lý do (tạo block rule ở `POL` nếu Block) -> gửi `Disconnect` (`Pending`) -> nhận confirm -> `Ended` & audit *(Unsupported chặn gửi; Bulk fail báo từng phiên)*.
- **`SES-FL-03` (Reconcile and End Session — NO, System):** Đọc sessions từ Adapter -> match external IDs (phát hiện missing/orphan) -> nhận `Stop`/evidence -> đóng phiên *(thiếu telemetry -> `Stale`; `Stop` đến trước `Start` -> lưu chờ đối soát)*.

#### Mô hình dữ liệu & Wireframe
- **`01. Session`:** `SessionId`, `TenantId`, `AttemptId`, `BindingId`, `ExternalSessionId`, `APId`, `SSIDMappingId`, `LocationSnapshot` (`JSON`), `CampaignRevisionId`, `AuthAttemptId`, `EffectivePolicyVersionId`, `ClientRef`, `Status` (`Pending/Active/Ended/Failed`), `ObservationState` (`Fresh/Stale/Unknown`), `StartedAt`, `EndedAt`, `LastObservedAt`, `EndReason`, `BytesIn`, `BytesOut`.
- **`02. SessionCommand`:** `CommandId`, `TenantId`, `SessionId`, `Operation` (`Authorize/Disconnect/ApplyPolicy`), `IdempotencyKey` (unique per tenant), `DesiredPolicyVersionId`, `Status` (`Pending/Confirmed/Failed/Unknown`), `ExternalRef`, `ErrorCode`, `RequestedAt`, `ResolvedAt`.
- **`03. AccountingEvent`:** `EventId`, `TenantId`, `SessionId` (nullable nếu chưa match), `SourceEventId` (dedupe), `Type` (`Start/Update/Stop`), `OccurredAt`, `ReceivedAt`, `Counters` (`JSON`), `MatchStatus` (`Matched/Unmatched/Quarantined`).
- **Wireframe:** *I. Access Sessions*; *II. Session detail* (traffic hiển thị `N/A` nếu thiếu); *III. Mobile View*.

---

### 2.15. `20261208-FL_SRS-LEAD-v1.0.xlsx` — Quản lý Lead và Consent (`LEAD`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-LEAD-v1.0.xlsx` (`WMP_SRS_Feature_LEAD`, Module: *Lead Management*, Code: `LEAD`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (15r), `5. Functional Requirements` (64r), `6. Business Rules` (11r), `7. Business Flows` (52r), `8. Data Definition` (65r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Marketing > Leads` | **Related Features:** `TEN, RBAC, PAG, AUTH, PORT, SES, STAT`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Quản lý tài liệu điều khoản/consent (`ConsentDocumentVersion`), thu thập bằng chứng consent append-only, lưu/chuẩn hóa/loại trùng lead, phân khúc (`Segment`), xuất dữ liệu có kiểm soát, rút consent (`Withdraw`), xử lý yêu cầu chủ thể dữ liệu (`DSR`) và thực thi retention. *Out of scope:* CRM automation, gửi quảng cáo hàng loạt, suy đoán danh tính từ thiết bị (MAC).
- **Tác nhân (Confirm: `TBD`):** `TA`, `ME`, `MA`, `AN`, `Guest`, `System`.

#### Yêu cầu chức năng (`LEAD-FR-01`..`LEAD-FR-11`)
- **`LEAD-FR-01` (TA, MA):** Tạo phiên bản điều khoản truy cập và consent marketing theo locale, mục đích (`AccessTerms/Marketing/OtherApproved`), nội dung, thời điểm hiệu lực; publish bất biến.
- **`LEAD-FR-02` (Guest, System):** Ghi quyết định consent/decline theo purpose, `DocumentVersionId`, attempt, UTC và evidence; tách điều khoản truy cập và marketing.
- **`LEAD-FR-03` (System):** Nhận form đã validate từ `PORT`/`AUTH`, chỉ lưu trường có mục đích hợp lệ; gắn `SourceSnapshot` (`campaign/page/AP/location`) và `Assurance`.
- **`LEAD-FR-04` (System):** Chuẩn hóa SĐT/email, liên kết/dedupe deterministic theo tenant và `Verified` identifier hoặc match rule đã duyệt (**cấm merge 2 lead chỉ vì MAC**).
- **`LEAD-FR-05` (TA, ME, MA, AN):** Xem/lọc lead theo source, thời gian, consent, assurance, tags; mask contact mặc định (chỉ quyền `pii.view` mới xem đầy đủ).
- **`LEAD-FR-06` (TA, ME):** Xem timeline submission/consent, sửa tags/notes; lưu provenance, không ghi đè evidence gốc.
- **`LEAD-FR-07` (TA, ME, AN):** Tạo segment theo filter cho phép, preview số lượng và lưu filter version.
- **`LEAD-FR-08` (TA, ME):** Xuất CSV/XLSX theo filter, scope và purpose; bắt buộc quyền `pii.export`, ghi audit, link tải có TTL.
- **`LEAD-FR-09` (Guest, TA, System):** Tiếp nhận yêu cầu rút consent đã xác minh, cập nhật trạng thái theo purpose, chặn export/marketing tiếp theo; giữ evidence lịch sử.
- **`LEAD-FR-10` (TA):** Quản lý `DataRequest` (Access, Rectify, Erase, Withdraw): xác minh chủ thể, đánh giá retention/`LegalHold`, theo dõi tiến độ.
- **`LEAD-FR-11` (System):** Chạy job retention theo cấu hình `TEN` để xóa/ẩn danh lead/submission/contact/evidence theo loại; giữ metric aggregate không định danh, ghi audit.
- *FR to Task Mapping:* 50 task (`LEAD-API-001..009`, `LEAD-UI-001..007`, `LEAD-BL-001..010`, `LEAD-UT-001..011`, `LEAD-MT-001..011`).

#### Quy tắc nghiệp vụ (`LEAD-BR-01`..`LEAD-BR-09`)
- **`LEAD-BR-01` (Purpose Limitation):** Mỗi field và consent có purpose rõ; không thu ngoài schema; không mặc định check marketing consent.
- **`LEAD-BR-02` (Consent Evidence):** Append-only; `Withdrawn` không xóa lịch sử trước đó; trạng thái hiện tại lấy từ quyết định mới nhất hợp lệ.
- **`LEAD-BR-03` (Lead Identity):** Unique theo `TenantId + verified identifier` nếu không mâu thuẫn; self-declared không tự coi verified; xung đột đưa `Review`.
- **`LEAD-BR-04` (No Cross Tenant Merge):** Không dedupe giữa các tenant; `IdentifierHash` dùng salt/key theo tenant; MAC chỉ là client reference.
- **`LEAD-BR-05` (PII Access):** Mask mặc định; `pii.view`/`pii.export` là quyền riêng kèm scope location/purpose; `PA` không mặc nhiên đọc PII; check lại quyền cả lúc tạo lẫn lúc tải file export.
- **`LEAD-BR-06` (Marketing Eligibility):** Chỉ eligible khi consent còn hiệu lực và chưa withdraw (`LeadValid` ≠ `MarketingEligible`).
- **`LEAD-BR-07` (Export Security):** Chống CSV formula injection, mã hóa file tạm, link hết hạn, audit bộ lọc/count/purpose, không log full PII.
- **`LEAD-BR-08` (Retention and Erasure):** Job idempotent, tôn trọng `LegalHold`, xóa/ẩn danh downstream & export file; giữ aggregate vô danh.
- **`LEAD-BR-09` (Submission Idempotency):** Cùng `AttemptId + SubmissionKey` không tạo trùng submission/lead.

#### Luồng nghiệp vụ (`LEAD-FL-01`..`LEAD-FL-03`)
- **`LEAD-FL-01` (Collect Lead and Consent — Guest, System):** Guest submit form & chọn consent -> validate & ghi `ConsentEvidence` -> chuẩn hóa & match tạo/cập nhật Lead -> phát event `lead_created`/`submission_linked` không PII thô *(từ chối marketing vẫn cấp WiFi nếu điều khoản truy cập đạt)*.
- **`LEAD-FL-02` (Export Segment — TA, ME):** Chọn filter/segment/purpose -> check quyền & preview count -> chạy `LeadExport` job lọc consent -> kiểm tra quyền lại khi tải link.
- **`LEAD-FL-03` (Withdraw and Erase — Guest, TA):** Xác minh chủ thể -> ghi `Withdrawn` -> đánh giá `LegalHold` -> chạy job xóa/ẩn danh & audit.

#### Mô hình dữ liệu & Wireframe
- **`01. ConsentDocumentVersion`:** `DocumentVersionId`, `TenantId`, `Purpose` (`AccessTerms/Marketing/OtherApproved`), `Locale`, `VersionNo`, `Content`, `EffectiveAt`, `Status` (`Draft/Published/Retired`).
- **`02. Lead`:** `LeadId`, `TenantId`, `Name` (encrypted), `ContactRef` (encrypted), `IdentifierHash`, `Assurance` (`SelfDeclared/Verified/Review`), `Tags`, `CreatedAt`, `UpdatedAt`, `Status` (`Active/Review/Anonymized`).
- **`03. LeadSubmission`:** `SubmissionId`, `TenantId`, `LeadId`, `AttemptId`, `SubmissionKey` (unique `tenant+attempt`), `Fields` (`JSON` encrypted), `SourceSnapshot` (`JSON`), `SubmittedAt`.
- **`04. ConsentEvidence`:** `EvidenceId`, `TenantId`, `LeadId`, `AttemptId`, `DocumentVersionId`, `Purpose`, `Decision` (`Accepted/Declined/Withdrawn`), `OccurredAt`, `EvidenceRef`.
- **`05. DataRequest`:** `RequestId`, `TenantId`, `LeadId`, `Type` (`Access/Rectify/Erase/Withdraw`), `Status` (`Pending/Verified/Processing/Completed/Blocked`), `LegalHold` (`Boolean`), `Outcome`, `CreatedAt`.
- **`06. LeadExport`:** `ExportId`, `TenantId`, `ActorId`, `Filter` (`JSON`), `Status` (`Queued/Running/Ready/Failed/Expired`), `FileRef`, `ExpiresAt`.
- **Wireframe:** *I. Lead Management* (contact masked `09***123`); *II. Lead detail & export*; *III. Mobile View*.

---

### 2.16. `20261208-FL_SRS-STAT-v1.0.xlsx` — Thống kê và báo cáo (`STAT`)

#### Thông tin chung & Cấu trúc
- **File / Doc ID:** `20261208-FL_SRS-STAT-v1.0.xlsx` (`WMP_SRS_Feature_STAT`, Module: *Analytics & Reporting*, Code: `STAT`).
- **Phiên bản / Trạng thái:** `1.0` (`08/12/2026`, `BA – Draft for review`, Reviewer: `TBD`).
- **Cấu trúc (9 sheets):** `1. Cover` (14r), `2. Revision` (3r), `3. Feature Overview` (13r), `4. Actors` (15r), `5. Functional Requirements` (62r), `6. Business Rules` (13r), `7. Business Flows` (51r), `8. Data Definition` (43r), `9. Wireframe` (27r).
- **Menu Position:** `WMP > Thống kê > Dashboard` | **Related Features:** `TEN, RBAC, LOC, AP, CAM, PORT, AUTH, SES, LEAD, ADP`.

#### Tổng quan & Tác nhân (`Overview` & `Actors`)
- **Mục tiêu / Phạm vi:** Chuẩn hóa dữ liệu sự kiện (`Event Ingestion` & `Deduplication`), định nghĩa công thức chỉ số thống nhất và cung cấp 5 nhóm dashboard (`Access`, `Network`, `Location`, `Marketing`, `Lead`), drilldown/export aggregate và theo dõi chất lượng dữ liệu (`DataAsOf`, `Coverage`, `Reprocess`). *Out of scope:* Dự báo AI, định vị người dùng chính xác, phân tích nội dung truy cập Internet.
- **Tác nhân (Confirm: `TBD`):** `TA`, `NO`, `ME`, `MA`, `AN`, `System`.

#### Yêu cầu chức năng (`STAT-FR-01`..`STAT-FR-10`)
- **`STAT-FR-01` (System, Adapter):** Tiếp nhận sự kiện chuẩn từ `PORT`/`SES`/`AUTH`/`LEAD`/`ADP`; xác minh tenant/source, schema, `EventId`, timestamp & snapshot; lỗi đưa vào `Quarantined`.
- **`STAT-FR-02` (System):** Dedupe theo `source + SourceEventId`, xử lý late/out-of-order events & reconciliation không tăng trùng metric; ghi watermark (`DataAsOf`) & độ trễ.
- **`STAT-FR-03` (TA, NO, ME, MA, AN):** Lọc dashboard theo khoảng ngày, timezone, Location/AP, SSID, campaign/page revision và method trong scope.
- **`STAT-FR-04` (TA, NO, AN):** *Access Analytics:* Hiển thị portal attempts, phiên xác nhận, auth success/fail, distinct `ClientRef` và returning verified identity tách riêng; trend ngày/giờ.
- **`STAT-FR-05` (TA, NO, AN):** *Network Analytics:* Hiển thị concurrent confirmed fresh sessions, duration trung bình, `BytesIn`/`BytesOut`, AP health, auth/authorize failure (`N/A` nếu thiếu capability/counter).
- **`STAT-FR-06` (TA, NO, AN):** *Location Analytics:* Thống kê theo `Location` snapshot, AP/SSID & khung giờ; drilldown Site -> AP, không tự tính lại lịch sử theo cây mới.
- **`STAT-FR-07` (TA, ME, MA, AN):** *Marketing Analytics:* Page views, CTA clicks, CTR, form submissions, funnel theo campaign/page revision (phân biệt rõ *event count* và *distinct attempt count*).
- **`STAT-FR-08` (TA, ME, MA, AN):** *Lead Analytics:* New leads, submissions, lead verified, marketing eligible, duplicate/review và conversion (áp scope/consent/purpose).
- **`STAT-FR-09` (TA, NO, ME, MA, AN):** Drilldown nguồn metric cho phép; export aggregate (không PII) kèm `generatedAt`/`dataAsOf` và định nghĩa metric.
- **`STAT-FR-10` (TA, NO, AN, System):** Hiển thị `last refresh`, watermark, số event lỗi/missing, `source coverage`, trạng thái `partial`; hỗ trợ `Reprocess` window idempotent có audit.
- *FR to Task Mapping:* 47 task (`STAT-API-001..009`, `STAT-UI-001..008`, `STAT-BL-001..010`, `STAT-UT-001..010`, `STAT-MT-001..010`).

#### Quy tắc nghiệp vụ (`STAT-BR-01`..`STAT-BR-11`)
- **`STAT-BR-01` (Time Window):** Filter `[start, end)` theo timezone chọn quy về **UTC**; `OccurredAt` xác định bucket, `ReceivedAt` đo độ trễ; invalid/future quá ngưỡng -> quarantine.
- **`STAT-BR-02` (Access Metric):** `Portal attempts` = count distinct `AttemptId` Started; `Confirmed sessions` = count distinct `SessionId` xác nhận `Active/Ended`.
- **`STAT-BR-03` (Identity Metric):** `Distinct client refs` ≠ `unique people`; `Returning guest` chỉ tính từ verified identity có phiên xác nhận trước window và hợp lệ consent.
- **`STAT-BR-04` (Auth Rate):** `Auth success rate = Success / (Success + Failed + Expired) × 100` (loại `Pending`; mẫu số `0` -> `N/A`).
- **`STAT-BR-05` (Network Metrics):** `Concurrent confirmed fresh` = phiên start ≤ t, chưa confirmed end tại t và observation `Fresh`; `Duration avg` trên phiên `Ended` hợp lệ; `Bytes` = tổng delta hợp lệ kèm `Coverage`.
- **`STAT-BR-06` (Marketing Metrics):** `Page views` = count distinct valid `page_viewed` `EventId`; `CTA clicks` = count distinct `CTA_clicked` `EventId`; `CTR funnel = distinct attempts có CTA / distinct attempts có page_viewed cùng cohort × 100` (không trộn tỷ lệ event-count với attempt-count).
- **`STAT-BR-07` (Funnel Cohort):** Cohort = attempts started trong window theo snapshot campaign, tuần tự: `viewed -> clicked -> submitted -> auth success -> authorize confirmed -> lead linked` (`N/A` nếu stage không áp dụng).
- **`STAT-BR-08` (Lead Metric):** `New leads` = distinct `LeadId` `CreatedAt` trong window (loại test/review); `Lead conversion` theo cohort; `Marketing eligible` là trạng thái snapshot tại `DataAsOf`.
- **`STAT-BR-09` (Historical Attribution):** Dùng snapshot Location/AP/CampaignRevision/PageVersion lúc phát sinh event; move AP hoặc sửa campaign không đổi báo cáo lịch sử.
- **`STAT-BR-10` (Data Completeness):** Thiếu dữ liệu/capability -> `N/A`/`partial` (**cấm ghi `0` giả**); chỉ trả `0` khi dữ liệu hợp lệ đầy đủ và count rỗng.
- **`STAT-BR-11` (Scope and Privacy):** Theo tenant & Location scope; ẩn PII trên dashboard; suppress aggregate nhỏ theo ngưỡng privacy; không xuất raw PII qua `STAT`.

#### Luồng nghiệp vụ (`STAT-FL-01`..`STAT-FL-03`)
- **`STAT-FL-01` (Ingest and Aggregate — System, Adapter):** Validate schema/time/source -> lưu event (dedupe hoặc quarantine) -> chuẩn hóa snapshot/bucket -> recompute & tăng revision/watermark khi có late event.
- **`STAT-FL-02` (View Dashboard and Drilldown — AN, NO, ME):** Chọn range/timezone/filter -> truy aggregate kèm `DataAsOf`, `Coverage`, `N/A` -> drilldown nguồn đã mask.
- **`STAT-FL-03` (Export or Reprocess — TA, AN):** Check quyền & estimate dữ liệu -> chạy `ReportJob` (`Export`/`Reprocess`) -> xuất file/revision kèm `DataAsOf`, định nghĩa metric & audit.

#### Mô hình dữ liệu & Wireframe
- **`01. AnalyticsEvent`:** `EventId`, `TenantId`, `Source`, `SourceEventId` (unique `tenant+source+ID`), `Type`, `OccurredAt`, `ReceivedAt`, `SnapshotRefs` (`JSON`), `AttemptId`, `SessionId`, `LeadId`, `Payload` (`JSON`, no raw PII), `Status` (`Accepted/Quarantined`).
- **`02. MetricAggregate`:** `AggregateId`, `TenantId`, `MetricCode`, `BucketStart`, `BucketEnd` (exclusive), `Dimensions` (`JSON`), `Numerator`, `Denominator`, `Value` (nullable `N/A`), `Coverage`, `DataAsOf` (watermark), `Revision`.
- **`03. ReportJob`:** `ReportJobId`, `TenantId`, `ActorId`, `Filter` (`JSON`), `Type` (`Export/Reprocess`), `Status` (`Queued/Running/Ready/Failed`), `DataAsOf`, `FileRef`, `CreatedAt`.
- **Wireframe:** *I. Analytics & Reporting*; *II. Dashboard filters & charts* (Date/timezone, Location/AP/SSID, Campaign/Page, Access trend, Network health, Conversion funnel, Lead analytics, Data quality); *III. Mobile View*.

---
## 3. Ghi chú đối chiếu nhanh với phạm vi CTIN Smart WiFi V1.0 (PoC)

`WMP_SRS_v1.0` đặc tả bức tranh **nền tảng thương mại/MVP hoàn chỉnh** (15 module, quản trị đa tenant tự phục vụ, Page Builder, Campaign scheduling, OTP/Voucher, Lead/CRM/DSR, Dashboard Analytics, Multi-vendor SDK). Trong khi đó, **CTIN Smart WiFi V1.0 (PoC 6–8 tuần)** (`Planning/01..05`) chỉ tập trung chứng minh **luồng Captive Portal theo dự án/điểm triển khai, Fail-Closed, tách rời Adapter trên phần cứng thật HPE Networking Instant On AP22 và đối chiếu log** trên 1 Linux VM (`Nginx + FastAPI + PostgreSQL`, kèm tùy chọn `--profile radius`).

### 3.1. Bảng ánh xạ `WMP_SRS_v1.0` với phạm vi PoC & Giai đoạn MVP/Mở rộng

| Module `WMP_SRS_v1.0` | Thuộc phạm vi PoC hiện tại (`Planning/01..05`) | Thuộc giai đoạn MVP / Mở rộng sau PoC |
| :--- | :--- | :--- |
| **`PORT` (Captive Portal)** | **Cốt lõi PoC:** Trang chào động theo dự án/site (`GET /portal`, `POST /portal/decision`), `session_token` ngẫu nhiên dùng 1 lần có TTL (`portal_sessions`), chống replay nguyên tử (`UPDATE ... WHERE status = 'INIT' AND expires_at > NOW()`), chống Open Redirect (`https` + `allowed_grant_hosts`), **Fail-Closed** (`400`/`403`/`503`, không redirect khi lỗi/từ chối). | Tải asset đa dạng ngoài trang chào tĩnh/động cơ bản, trang `Portal diagnostics` UI cho `NO`, cơ chế resume attempt phức tạp, hỗ trợ `PortalEvent` tách rời client/server đầy đủ. |
| **`AUTH` (Guest Authentication)** | **Rút gọn mức PoC (Click-through / Đồng ý-Từ chối):** Chỉ có thao tác bấm **Đồng ý** hoặc **Từ chối** điều khoản truy cập; **không thu thập PII thật** (`NFR`/PoC rule). | Form thu thập thông tin, **SMS/Email OTP**, **Zalo OA / Facebook / TikTok Social Login**, **Voucher management & redemption**, nhận diện Returning Guest có consent. |
| **`TEN` & `LOC` (Tenant & Location)** | **Tối giản phía DB (không có Admin UI):** Mô hình hóa qua 2 bảng `projects` và `deployment_sites` trong PostgreSQL với **2 cấu hình dự án mẫu giả lập** (`proj-demo-a` / `site-a-lab-01`, `proj-demo-b` / `site-b-lab-02`), resolve `(project_id, site_id)` hoàn toàn phía server. | UI tạo/kích hoạt/tạm ngừng/archive Multi-tenant, Resource Quota, Tenant Branding tự phục vụ, custom `PortalDomain`, cây Location 4 cấp (`Site/Building/Floor/Zone`), Floor Plan & pin tọa độ `X/Y`. |
| **`ADP` & `AP` (Adapter & Device)** | **Hợp đồng `VendorAdapter` chuẩn hóa 6 phương thức** trong FastAPI (`capabilities`, `parse_entry_request`, `validate_grant_target`, `build_grant_action`, `build_decline_action`, `extract_reconciliation_keys`), **zero `if vendor == ...`**. Chạy thật trên **1 dòng thiết bị mục tiêu: HPE Networking Instant On Access Point AP22** (`hpe_instant_on`) + **`mock` adapter** (chỉ phục vụ dev/test cục bộ, không tính Gate `3/3` OS). | Hệ sinh thái **Adapter SDK 12 hàm**, Adapter Registry/Release signing/Checksum, nâng cấp & rollback binding, inventory nhiều AP/Group, Bulk CSV import, và **mở rộng đa hãng** (Ruckus, Ubiquiti/UniFi, MikroTik, TP-Link, Meganet, Zebra). |
| **`POL` & `PRV` (Policy & Provisioning)** | **Thiết lập tĩnh ở mức lab / hạ tầng:** `allowed_grant_hosts`, `login_ttl_seconds`, Guest VLAN cô lập mạng nội bộ, `Allowed Domains` walled garden và tắt *Fail-Open/Bypass* cấu hình trực tiếp trên **AP22** & Firewall lab bởi `Network`; `WalledGarden` & allowlist đích cấp quyền kiểm tra ở Adapter + `PortalService`. | `PolicyVersion` động (bandwidth `UpKbps/DownKbps`, `TrafficQuotaBytes`, `ConcurrentLimit`), `Allowlist/Blocklist` động, `ConnectionProfile` UI, Auto-discovery, Provisioning job bất đồng bộ (`ProvisionJob`), readback & drift detection (`PRV`). |
| **`SES` (Session Management)** | **Vòng đời phiên Portal & Đối chiếu log:** Bảng `portal_sessions` (`INIT -> CONSENTED / DECLINED -> GRANT_INITIATED -> EXPIRED / ERROR`), đồng bộ `Etc/UTC` (`±5s`), log JSON chuẩn với `hash_client_mac()` (HMAC-SHA256), đối chiếu `audit_events` <-> log HPE Instant On Cloud Portal / AP22 và tùy chọn **FreeRADIUS (`--profile radius`: `UDP 1812/1813`, `RFC 2865/2866`, `Acct-Session-Id`)**. | Vòng đời phiên mạng đầy đủ (`Pending/Active/Ended/Failed` tách `ObservationState Fresh/Stale/Unknown`), điều khiển `Disconnect` / `ApplyPolicy` (CoA) / `Block Client` trực tiếp từ WMP UI, tính byte delta từ `AccountingEvent`. |
| **`STAT` (Analytics & Reporting)** | **Lót đường Schema (`audit_events`):** Chuẩn hóa sẵn `event_type` (`IMPRESSION`, `CLICK` lót đường MVP CTR, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`) và index `idx_audit_events_analytics_ctr` phục vụ đối chiếu log PoC và không phải migrate phá vỡ schema khi lên MVP. | Pipeline `Event Ingestion` / `Quarantined` / `Reprocess`, Dashboard 5 mảng (`Access`, `Network`, `Location`, `Marketing`, `Lead`), tính **CTR / Funnel / New vs Return user**, export báo cáo aggregate có `DataAsOf` & `Coverage`. |
| **`PAG`, `CAM`, `LEAD`, `RBAC`, `CAT`** | **Ngoài phạm vi PoC** (trừ vai trò quản trị dự án mức RACI nội bộ nhóm nghiên cứu và dùng `1 trang chào động` cho 2 dự án mẫu). | **Page Builder kéo thả (`PAG`)**, **Campaign scheduling/DST/Conflict resolver (`CAM`)**, **Lead/Consent/DSR/PII encryption/e-Voucher (`LEAD`)**, **Multi-tenant RBAC UI & AuditLog (`RBAC`)**, **Vendor & Firmware Catalog (`CAT`)**. |

---

### 3.2. Các điểm đồng thuận & Lưu ý kỹ thuật khi đối chiếu baseline

1. **Sự nhất quán về nguyên tắc cốt lõi giữa `WMP_SRS_v1.0` và `Planning/02..03`:**
   - **Tách Control Plane và Data Plane (`SL_SRS` 4.II.3, `PORT-BR-04`):** Cả hai bộ tài liệu đều khẳng định thao tác bấm nút/submit trên Portal (`GRANT_INITIATED` trong PoC; `Pending` trong `SES`) **không đồng nghĩa** thiết bị khách đã có Internet — chỉ khẳng định khi có bằng chứng xác thực từ phía mạng (`AP22` log / `RADIUS Accounting Start`).
   - **Fail-Closed & Chống giả mạo (`NFR-06/07/11`, `PORT-BR-01/02/06/07`):** Tuyệt đối không tin `tenant_id`/`project_id` do trình duyệt gửi; dùng opaque `session_token` dùng 1 lần; whitelist đích cấp quyền (`https` + `allowed_grant_hosts`) chống Open Redirect; sự cố hệ thống/DB/Adapter đều fail-closed.
   - **Không dùng MAC làm định danh con người dài hạn (`NFR-19`, `AUTH-BR-08`, `LEAD-BR-04`):** Cả `WMP_SRS_v1.0` và `Planning/02` đều cảnh báo **MAC Randomization** trên iOS/Android — trong PoC chỉ băm MAC (`client_mac_hash`) để đối chiếu log tức thời trong phiên, lên MVP phải dùng OTP/Zalo/verified token để định danh khách quay lại.
   - **Chuẩn thời gian UTC (`SL_SRS` 4.IV, `STAT-BR-01`):** Lưu trữ và đối chiếu log hoàn toàn theo **UTC** (PoC yêu cầu đồng bộ NTP `Etc/UTC` ngưỡng `±5s`).

2. **Chênh lệch thuật ngữ & phạm vi cần lưu ý tại Review #1:**
   - **Tên thực thể dữ liệu:** `WMP_SRS_v1.0` gọi `Tenant / Location / AccessPoint / PortalAttempt / Session`, trong khi PoC gọi gọn là `projects / deployment_sites / portal_sessions / audit_events`. Kiến trúc PoC đã tách `VendorAdapter` và `audit_events` sẵn sàng để tiến hóa sang 5 module MVP (`Delivery -> Analytics -> RADIUS -> CMS -> NMS`) mà không đập bỏ lõi.
   - **Phạm vi hợp đồng Adapter:** `ADP-FR-02` định nghĩa 12 hàm cho vòng đời đầy đủ (gồm discovery, provision, policy, stats), còn `VendorAdapter` của PoC tinh gọn còn **6 phương thức** tập trung vào luồng Captive Portal & đối chiếu log (`capabilities`, `parse_entry_request`, `validate_grant_target`, `build_grant_action`, `build_decline_action`, `extract_reconciliation_keys`).
   - **Trạng thái hoàn thiện của `WMP_SRS_v1.0`:** Toàn bộ 16 file đang ở trạng thái **`Draft for review`** (`Reviewer: TBD`, `Confirm` actor: `TBD`), kèm 7 điểm mở hệ thống **`TBD-01`..`TBD-07`** (trong đó `TBD-02` về *Vendor/model/firmware/access method* và `TBD-04` về *domain/DNS/TLS* đang được PoC trực tiếp xác minh thực nghiệm trên **HPE Networking Instant On AP22** ở Tuần 2 trước Review #1).
