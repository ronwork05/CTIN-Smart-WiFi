# Lộ trình triển khai PoC (6–8 tuần) & Phân vai RACI — CTIN Smart WiFi V1.0

Tài liệu này cụ thể hóa kế hoạch nghiên cứu PoC 6–8 tuần cho mảng phần mềm, đồng bộ với mảng mạng (Network) và Project Owner (PO), dựa trên `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (Slide 2–3, 7–11) và các cập nhật kiến trúc/quy trình từ `Wifi Marketing solution for store_sent.pdf`, đã chuẩn hóa thiết bị phần cứng mục tiêu PoC sang **HPE Networking Instant On Access Point AP22**.

---

## 1. Điều kiện khởi động (Entry Gate — Slide 7 & 12)

Đồng hồ **6–8 tuần** chỉ bắt đầu tính chính thức khi đáp ứng đủ **2 điều kiện bắt buộc**:
1. Nhóm nghiên cứu được cấp **quyền quản trị lab** đầy đủ (VM Linux, quyền cấu hình SSID/Guest VLAN/Firewall và **HPE Instant On Cloud Portal** quản lý AP22).
2. Có thiết bị thật **HPE Networking Instant On Access Point AP22** sẵn sàng kết nối và kiểm thử trong lab.

Ngay đầu Tuần 1, nhóm phải làm rõ và trình PO chốt 5 điểm sau:
- Đối chiếu 2 tài liệu baseline gốc (**PRD/SRS** và **Product Backlog V1.0**) với phần tóm tắt trong kickoff *(cập nhật 09/12/2026: đã lập chỉ mục & đối chiếu bộ `WMP_SRS_v1.0` gồm 16 tệp `.xlsx` tại `README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md` và trình PO xác nhận vai trò baseline Platform/MVP cùng vị trí `Product Backlog V1.0` trước Review #1 — xem `A-01`)*.
- Kiểm tra thực trạng mã mẫu `v0.1.0-poc` từ Sprint 1 (cập nhật ngày 09/12/2026 theo `CTIN/Reports/Report_09.12.26.S.md`: nhánh `main` tại `5a51a47` chưa có mã nguồn triển khai và chưa gắn tag `v0.1.0-poc`, Ubuntu Lab VM `ubuntu-docker-lab` đã sẵn sàng điều kiện tiên quyết W1; 2 nhánh chuẩn bị kỹ thuật độc lập là `feat/poc-scaffold` [`ac6dffd`, `33/33` `pytest` passed] và `feat/db-schema-and-adapter-contract` [`cc69917`, `22/22` `pytest` passed] đã được tích hợp sạch lên nhánh `integration/poc-core` [`106/106` `pytest` passed trên SQLite cục bộ], nhưng việc hợp nhất vào `main` và gắn tag PoC chỉ thực hiện **sau Review #1 / phê duyệt của PO**).
- Chốt số lượng nhân sự Dev tham gia thực tế (**1 Dev** hay **2 Dev**).
- Chốt bộ **2 cấu hình dự án mẫu giả lập** (`proj-demo-a`, `proj-demo-b` — dữ liệu hoàn toàn không phải dữ liệu thật của khách hàng).
- **PO ký duyệt (`sign-off`)** chuẩn hóa phần cứng mục tiêu PoC là **HPE Networking Instant On Access Point AP22** (`hpe_instant_on`) kèm `mock` adapter (chỉ dùng cho phát triển/kiểm thử cục bộ).

---

## 2. Ranh giới phạm vi PoC — Chống trượt phạm vi (Scope Creep)

Tài liệu tham chiếu thương mại (`Wifi Marketing solution for store_sent.pdf`) mô tả hệ sinh thái **MVP/Production hoàn chỉnh**. Để bảo đảm hoàn thành đúng hạn **6–8 tuần**, PoC giữ nguyên phạm vi cốt lõi của Slide 3 và chỉ **chuẩn hóa dữ liệu/ranh giới module** để mở đường cho MVP.

| Nhóm tính năng / Kiến trúc | Trong phạm vi PoC (In-scope) | Ngoài phạm vi PoC (MVP / Production) |
| :--- | :--- | :--- |
| **Captive Portal (Delivery)** | 1 trang chào động theo ngữ cảnh dự án/điểm triển khai; thao tác **Đồng ý** hoặc **Từ chối**; cấp quyền theo phiên qua Nginx HTTPS 443 + FastAPI. | Portal Builder kéo thả; đa định dạng quảng cáo nâng cao (video streaming, minigame HTML5, survey phức tạp, agenda/lucky draw WiFi Event). |
| **Multi-project / Cho thuê theo dự án** | 2 cấu hình dự án mẫu giả lập (`proj-demo-a`, `proj-demo-b`); ánh xạ chính xác `(project_id, site_id)` phía server qua bảng `deployment_sites`. | Multi-tenant admin UI hoàn chỉnh, quy trình duyệt chiến dịch nhiều khâu, Smart Targeting theo ngày đặc biệt/nhân khẩu học. |
| **Tích hợp thiết bị & AAA** | Chạy thật và thu bằng chứng trên **HPE Networking Instant On Access Point AP22** (`hpe_instant_on`, External Captive Portal — phương thức AAA / **RADIUS `1812/1813` + Accounting** theo kết quả xác minh lab AP22 & phê duyệt PO); chuẩn hóa `VendorAdapter` Contract + `Mock Adapter` (`mock`, chỉ phục vụ phát triển & kiểm thử tự động nội bộ). | Mở rộng thêm các dòng/hãng khác (Ruckus, Ubiquiti/UniFi, MikroTik, TP-Link, Meganet, Zebra); quản lý tập trung/giới hạn băng thông gói (2–2.5 Mbps/user) quy mô chuỗi. |
| **Dữ liệu & Báo cáo (Analytics)** | Lưu `portal_sessions` và `audit_events` trong PostgreSQL theo chuẩn sự kiện (`IMPRESSION`, `CLICK` lót đường MVP CTR, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`) phục vụ đối chiếu log. | Giao diện Dashboard báo cáo real-time, bản đồ phân bố cửa hàng, thống kê New vs Return user, KPI multi-campaign, export Excel. |
| **Xác thực định danh & Marketing nâng cao** | Không thu thập PII thật; chỉ dùng thao tác Đồng ý/Từ chối và dữ liệu giả lập. | SMS OTP, Zalo OA follow, Facebook/TikTok Social Login, tích hợp CRM/POS, kho e-voucher, remarketing tự động, tính phí. |
| **Hạ tầng, Vận hành & SLA** | 1 VM Linux chạy Docker Compose (`Nginx + FastAPI + PostgreSQL`, thêm profile tùy chọn `--profile radius`), healthcheck cơ bản và kịch bản kiểm tra tài nguyên VM. | Cụm multi-VM HA/DR (HA Proxy, MongoDB, Redis, RabbitMQ, Elasticsearch, Kubernetes/Helm), NMS giám sát 1.000 điểm, trực SLA 24/7 (15 phút phần mềm / 4 giờ hạ tầng). |

---

## 3. Lộ trình chi tiết 4 chặng (6–8 tuần)

### Chặng 1 (Tuần 1–2): Chốt nền móng, Hợp đồng Adapter & Xác minh Lab AP22

* **Tuần 1 — Thiết kế dữ liệu, Hợp đồng Adapter & Kiểm kê Lab AP22:**
  * **Dev 1:**
    * Kiểm tra hiện trạng repository (xác nhận `main` tại `5a51a47` chưa có `v0.1.0-poc` hay code ứng dụng; 2 nhánh chuẩn bị kỹ thuật `feat/poc-scaffold` và `feat/db-schema-and-adapter-contract` đã được tích hợp sạch lên nhánh `integration/poc-core` và giữ tách biệt khỏi `main` cho tới khi qua Review #1 / PO duyệt — xem `CTIN/Reports/Report_09.12.26.S.md`).
    * Thiết kế và chuẩn bị **PostgreSQL 16+ Schema & Seed mức PoC** (`001_schema.sql`, `002_seed_demo.sql`, `PortalRepository`, `state_machine.py` đã dựng sẵn từ `feat/db-schema-and-adapter-contract` và hoàn chỉnh trên `integration/poc-core`) gồm `projects`, `deployment_sites`, `portal_sessions` (vòng đời `INIT -> CONSENTED / DECLINED -> GRANT_INITIATED -> EXPIRED / ERROR`, cập nhật nguyên tử `WHERE status = 'INIT' AND expires_at > NOW()` và hết hạn theo đồng hồ DB) và `audit_events` (lót sẵn event types `IMPRESSION`, `CLICK`, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR` + `idx_audit_events_analytics_ctr` cho cả đối chiếu log PoC lẫn tính `Impression / Click / CTR` ở MVP), kèm bộ seed idempotent cho `proj-demo-a` (`site-a-lab-01`) và `proj-demo-b` (`site-b-lab-02`).
    * Soạn thảo và chuẩn hóa **Hợp đồng Adapter (`VendorAdapter`)** cho `hpe_instant_on` (stub Fail-Closed, chưa điền thông số lab chưa xác minh) + `mock` (dev-only) cùng khung FastAPI/Nginx/Docker (`integration/poc-core`, **`106/106` `pytest` passed**), tách rời hoàn toàn logic lõi Portal khỏi đặc thù từng hãng (giữ interface đủ tổng quát để sau PoC mở rộng thêm các hãng khác như Ruckus/UniFi/MikroTik mà không sửa state machine lõi).
  * **Network (Anh Nam):** Kiểm kê **HPE Networking Instant On Access Point AP22** (SKU/revision, firmware, chế độ quản lý trên HPE Instant On Cloud Portal — `Private Network Mode` hay `Router Mode`), dựng topology lab (Guest SSID/VLAN riêng, DHCP/DNS — kèm `RFC 8908/8910` nếu hạ tầng lab bật, Firewall cô lập hoàn toàn mạng nội bộ/DB/RADIUS `1812/1813` theo `RFC 2865/2866`, cấu hình `Allowed Domains` walled garden chỉ cho phép `HTTPS 443` tới Lab VM).
  * **PO:** Bàn giao 2 tài liệu baseline gốc (PRD/SRS & Backlog V1.0), cấp quyền truy cập lab/HPE Instant On Cloud Portal, duyệt bộ dữ liệu 2 dự án giả lập và chuẩn bị ký duyệt phạm vi phần cứng AP22.

* **Tuần 2 — Chuẩn bị Lab VM & Xác minh thực tế AP22 (Lab Verification):**
  * **Network (Anh Nam) + Dev:** **Xác minh thực tế trên lab AP22 (`lab-verified`)** các thông số thật: luồng External Captive Portal và phương thức AAA (RADIUS `UDP 1812/1813` + Accounting `Start`/`Interim-Update`/`Stop` theo `RFC 2865/2866` vs cơ chế browser-driven khả dụng trên firmware AP22; kiểm tra `RFC 8908/8910` nếu hạ tầng lab bật), tên tham số redirect thực tế, `Allowed Domains`, thời lượng session timeout, khả năng xuất log trên HPE Instant On Cloud Portal / AP22, và xác nhận tắt hoàn toàn mọi cấu hình *fail-open / bypass*.
  * **Dev 1:** **Đã xác minh điều kiện tiên quyết Lab VM Ubuntu (`ubuntu-docker-lab`):** Python `3.14.4` + `~/.venv`, `pytest 9.2.0`, Docker Engine `29.10.1` (non-root), Docker Compose `v5.8.1`, Git `2.53.0` và `timedatectl status` (`Time zone: Etc/UTC`, `NTP service: active`, `System clock synchronized: yes` cho đối chiếu log `±5s`); việc còn lại trước Review #1 là bổ sung thông số OS distro/CPU/RAM/Disk vào Inventory (`Planning/04`), chốt phương án chứng chỉ TLS/HTTPS qua Nginx bảo đảm Captive Network Assistant (CNA) trên iOS/Android/Windows không chặn, và cùng `Network (Anh Nam)` chốt **Ma trận kiểm thử (`Test Matrix`)**.

> **Mốc Review #1 (Cuối Tuần 2 — Gate "Lab sẵn sàng & Chốt thiết kế"):**
> - PO ký duyệt bộ tài liệu `Planning/01..05`, kết quả xác minh thực tế trên **HPE Networking Instant On AP22** (`lab-verified`), phương án AAA cho `hpe_instant_on`, `Adapter Contract` và `Test Matrix`.
> - **Mở cổng triển khai & hợp nhất mã nguồn:** Ngay sau khi PO phê duyệt tại Review #1, nhóm mới được phép hợp nhất nhánh `integration/poc-core` (đã gộp sạch `feat/db-schema-and-adapter-contract` + `feat/poc-scaffold`, đồng bộ `app/routers/portal.py` và validator Fail-Closed cho `MAC_HASH_SECRET` ngoài môi trường `development`, đạt `106/106` `pytest` trên SQLite) vào `main`, và chạy kiểm chứng E2E trên stack **PostgreSQL 16 + Nginx TLS 443** thật trên `ubuntu-docker-lab`.

---

### Chặng 2 (Tuần 3–4): Khởi tạo Codebase, Tích hợp AP22 thật & Hoàn thiện AAA / Fail-Closed

> **Quy tắc điều phối theo nhân sự (Slide 8):** Nếu nhóm chỉ có **1 Dev**, hoàn thiện lõi Portal + `mock` + `pytest` và luồng cơ bản trên **AP22 thật** trước (qua Review #2) rồi mới mở rộng cấu hình/kiểm thử nâng cao cho RADIUS Accounting & xử lý CNA. Nếu có **2 Dev**, Dev 2 có thể chuẩn bị song song profile `--profile radius` (`FreeRADIUS`), kịch bản `pytest` mở rộng và script đối chiếu log/redaction từ giữa Tuần 3.

* **Tuần 3 — Hợp nhất Codebase (`app/`, `tests/`, `nginx/`, `docker-compose.yml`), `Mock Adapter` & Tích hợp AP22 thật:**
  * **Dev 1:**
    * Hợp nhất sạch nhánh tích hợp `integration/poc-core` lên `main` theo phê duyệt Review #1 (đã hoàn tất gộp `feat/db-schema-and-adapter-contract` + `feat/poc-scaffold`, đồng bộ `app/routers/portal.py` và validator Fail-Closed cho `MAC_HASH_SECRET` ngoài `development`), và xác minh `docker compose up -d --build` / `down` chạy thông suốt trên container **PostgreSQL 16 (tự nạp `001_schema.sql` & `002_seed_demo.sql`) + Nginx HTTPS 443** thực tế (`edge_net` / `internal_db_net`).
    * Kiểm chứng lõi FastAPI + `PortalRepository`: resolve ngữ cảnh `(project_id, site_id)` từ DB `deployment_sites` (không tin tham số trình duyệt), kiểm tra `https` + `allowed_grant_hosts` chống Open Redirect, state machine nguyên tử `session_token` dùng 1 lần, Fail-Closed (`400/403/503`, không redirect khi lỗi), structured JSON logging chuẩn UTC (`session_id`, `timestamp_utc`, `hash_client_mac`), tuyệt đối không có `if vendor == ...` trong FastAPI.
    * Hoàn thiện kiểm thử **`Mock Adapter` (`mock`)** và chạy pass trọn bộ `pytest` hợp nhất (state machine nguyên tử, Open Redirect, Fail-Closed, AST zero vendor branching và 2 dự án mẫu) trên cả môi trường container PostgreSQL 16 thật.
    * Hiện thực **`hpe_instant_on` Adapter** theo đúng thông số đã xác minh thực tế trên AP22 lab ở Tuần 2; chạy kiểm thử trên **HPE Networking Instant On AP22 thật** cho các ca: (1) Đồng ý & có Internet trên cả `proj-demo-a` và `proj-demo-b`; (2) Từ chối giữ chặn Internet; (3) Hết hạn login session trên Portal & hết hạn phiên mạng trên AP22; (4) Tamper URL / Open Redirect / Replay / dừng FastAPI hoặc PostgreSQL để chứng minh Fail-Closed và cô lập mạng nội bộ; (5) Sanity check sớm trên **iOS, Android, Windows**.
  * **Network:** Cấu hình External Captive Portal, `Allowed Domains`, session timeout và ACL cô lập Guest VLAN trên AP22/Firewall; xuất log AP22/Portal cùng Dev đối chiếu; lưu bản sao cấu hình rollback đã ẩn bí mật.

> **Mốc Review #2 (Cuối Tuần 3 — Gate "Luồng AP22 thật đầu tiên"):**
> - Demo trực tiếp trên **HPE Networking Instant On AP22 thật**: mở trang chào 2 dự án mẫu, Đồng ý vào Internet, Từ chối/Hết hạn/Lỗi giữ chặn mạng, và đối chiếu được log bước đầu giữa Portal <-> thiết bị mạng. PO duyệt chuyển sang hoàn thiện AAA/RADIUS & chạy full ma trận `3/3` OS.

* **Tuần 4 — Hoàn thiện AAA / RADIUS Accounting (`--profile radius`) & Tinh chỉnh CNA:**
  * **Dev 1 / Dev 2:**
    * Nếu phương án AAA được duyệt dùng RADIUS: kích hoạt và hoàn thiện profile `--profile radius` (`FreeRADIUS` chỉ lắng nghe UDP `1812` Auth và `1813` Accounting trên mạng quản trị lab, tuyệt đối chặn từ Guest VLAN), đồng bộ trạng thái phiên với PostgreSQL và kiểm chứng cặp bản tin **RADIUS Accounting `Start` / `Stop`** kèm **`Acct-Session-Id`**.
    * Xử lý các tinh chỉnh về CNA redirect, TLS header và timeout trên **AP22 thật**.
  * **Network:** Kiểm chứng lại ACL cô lập mạng nội bộ (bao gồm chặn Guest VLAN truy cập `UDP 1812/1813`, DB port, SSH VM, IP quản trị AP22) và hoàn thiện quy trình rollback cấu hình lab.
  * **PO:** Review tiến độ tuần; ra quyết định kịp thời nếu AP22 phát sinh giới hạn firmware/log hoặc cần điều chỉnh cấu hình AAA.

---

### Chặng 3 (Tuần 5–6): Ma trận kiểm thử đầy đủ, Tái lập độc lập & Nghiệm thu PO

* **Tuần 5 — Chạy Ma trận `3/3` OS trên AP22 thật & Gom bằng chứng:**
  * **Dev 1 / Dev 2 + Network:**
    * Thực thi trọn vẹn **Test Matrix** trên **HPE Networking Instant On Access Point AP22 thật** với đủ **3/3 OS (iOS, Android, Windows)**; ghi đầy đủ thông số môi trường thực tế (`lab-verified`: model/SKU AP22, firmware, chế độ quản lý, phiên bản OS).
    * Thực hiện **Đối chiếu log (Log Reconciliation)** cho mọi ca kiểm thử giữa Portal/PostgreSQL và log HPE Instant On Cloud Portal / AP22 / FreeRADIUS (khớp theo `session_id`, `client_mac_hash`/`client_mac`, `ap_mac`, `timestamp_utc` trong ngưỡng **`±5s`**, cộng thêm **`Acct-Session-Id`** nếu bật RADIUS Accounting).
    * Xử lý dứt điểm các lỗi tương thích CNA/TLS/redirect trên từng OS; chạy quy trình **ẩn dữ liệu nhạy cảm (redaction)** trên toàn bộ log và ảnh/video bằng chứng.
    * Tổng hợp **Ma trận hỗ trợ & Giới hạn Adapter `hpe_instant_on`** và **Danh sách lỗi tồn đọng**.

* **Tuần 6 — Đóng gói tái lập, Báo cáo đề xuất MVP & Demo nghiệm thu:**
  * **Dev 1 / Dev 2:**
    * Đóng gói **Bản chạy tái lập**: gắn tag PoC trên Git, hoàn thiện cấu hình mẫu đã ẩn bí mật, bộ seed dữ liệu giả lập, kịch bản demo và `README.md` hướng dẫn dựng/dừng lab từng bước.
    * **Kiểm thử tái lập độc lập (bắt buộc theo Slide 11):** Một thành viên **không phải người viết chính** dựng lại toàn bộ hệ thống từ đầu trên Ubuntu VM sạch theo đúng `README.md` (`docker compose up/down`, `pytest`, `timedatectl status`) và chạy thành công kịch bản demo; chỉnh sửa ngay các bước thiếu rõ ràng trong tài liệu.
    * Hoàn thiện **Báo cáo gửi PO (Slide 10)** gồm: sơ đồ dữ liệu mức PoC, **Threat Model mức PoC**, đánh giá công sức tích hợp **HPE Networking Instant On AP22** & chi phí mở rộng sang các hãng khác, và **Đề xuất kiến trúc & lộ trình MVP** (tổng hợp bài học từ mô hình PDF tham chiếu):
      1. Phân tích phương án đầu tư: *Tự phát triển nội bộ* vs *Thuê License (100.000 VNĐ/AP/tháng)* vs *White-label* dựa trên dữ liệu công sức tích hợp thực tế của PoC.
      2. Định vị bước tiếp theo theo quy trình 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`): sau khi PoC hoàn thành `Test Lab` trên AP22, giai đoạn MVP nên mở **Pilot `Test Small size` tại 1 điểm triển khai thật** với người dùng thật trước khi nhân rộng chuỗi.
      3. Lộ trình tiến hóa từ PoC (`FastAPI + PostgreSQL`) sang kiến trúc **5 module MVP (`CMS / Delivery / Analytics / RADIUS / NMS`)** và quy trình nâng cấp chuẩn có cổng **UAT & Rollback**.
      4. Cảnh báo rủi ro chuyển sang MVP: tác động của **MAC Randomization** trên iOS/Android tới chỉ số *New vs Return customer* (cần định danh qua OTP/Zalo/Cookie) và yêu cầu tuân thủ bảo vệ dữ liệu cá nhân (PII) khi bắt đầu thu thập tên/SĐT.
  * **PO:** Thẩm định bộ bằng chứng, rà soát các điểm còn mở và chủ trì buổi nghiệm thu cuối PoC.

> **Mốc Review #3 (Cuối Tuần 6 — Gate "Demo nghiệm thu PoC"):**
> - Demo trực tiếp luồng thật trên **Instant On AP22**, kiểm tra bài test tái lập độc lập theo `README.md`, rà soát 4 nhóm tiêu chí nghiệm thu & Gate `3/3` OS để PO ký kết luận **Đạt** hoặc **Cần bổ sung**.

---

### Chặng 4 (Tuần 7–8): Quỹ dự phòng có kiểm soát (Slide 9)

Chỉ kích hoạt Tuần 7–8 khi xảy ra một trong các tình huống sau và **phải được PO phê duyệt lại phạm vi + mốc cập nhật**:
- Chậm bàn giao phần cứng **AP22**, quyền **HPE Instant On Cloud Portal** hoặc quyền quản trị lab từ đối tác/nội bộ.
- Phải điều chỉnh hoặc chuyển đổi phương thức AAA / **RADIUS Accounting** trên **AP22** giữa chừng kéo theo dựng lại cấu hình và chạy lại kiểm thử đối chiếu log.
- Lỗi tương thích thiết bị đầu cuối / CNA / firmware buộc phải nâng cấp firmware AP22 hoặc tái thiết kế luồng redirect và chạy lại toàn bộ ma trận `3/3` OS.

---

## 4. Ma trận phân vai RACI (Slide 8)

Ký hiệu: **R** (*Responsible* — Thực thi chính) · **A** (*Accountable* — Phê duyệt/Chịu trách nhiệm cuối) · **C** (*Consulted* — Phối hợp/Tham vấn) · **I** (*Informed* — Cập nhật thông tin).

| Đầu việc chính | Dev 1 (Software Lead) | Dev 2 (nếu có) | Network (Anh Nam) | PO |
| :--- | :---: | :---: | :---: | :---: |
| Đối chiếu baseline, chốt phạm vi AP22 & Entry Gate | C | I | C | **A / R** |
| Thiết kế kiến trúc Portal, DB Schema, Adapter Contract | **R** | C | C | **A** |
| Chuẩn bị, hợp nhất mã nguồn (`app/`, `tests/`, `nginx/`, `docker-compose.yml`) & `Mock Adapter` lên `main` (sau Review #1) | **R** | C | I | **A** (duyệt Review #1) |
| Topology lab, Guest SSID/VLAN, Firewall cô lập, `Allowed Domains`, cấu hình AP22 & rollback | C | I | **R** | **A** |
| Adapter `hpe_instant_on` (**Instant On AP22**), 2 dự án mẫu & nhánh RADIUS (`--profile radius`, nếu bật) | **R** | C (hoặc **R** phần RADIUS/test nếu có) | C | **A** (chốt AAA) |
| Thực thi Test Matrix (`3/3` OS trên AP22 thật) & đối chiếu log `UTC ±5s` | **R** | **R** | **R** | I |
| Ẩn dữ liệu bằng chứng (`redaction`), tổng hợp lỗi & giới hạn AP22 | **R** | **R** | C | I |
| Đóng gói repo/tag PoC & bài test tái lập độc lập theo `README.md` | C (viết README) | **R** (chạy thử) | C | **A** |
| Threat model PoC, báo cáo kết quả & đề xuất kiến trúc MVP | **R** | C | C | **A** |

---

## 5. Tổng hợp Hồ sơ bàn giao & Tiêu chí nghiệm thu (Slide 10 & 11)

### Bốn nhóm Hồ sơ bàn giao (Slide 10)
1. **Bản chạy tái lập:** Repository + tag PoC, cấu hình mẫu đã ẩn bí mật, dữ liệu giả lập (2 dự án mẫu `proj-demo-a` & `proj-demo-b`), kịch bản demo và `README.md` dựng/dừng lab.
2. **Hồ sơ tích hợp:** Sơ đồ topology và luồng AAA trên AP22, inventory lab (`lab-verified`: model/firmware/chế độ quản lý/OS), `Adapter Contract`, cấu hình thiết bị mạng đã ẩn bí mật và quy trình rollback.
3. **Bộ bằng chứng:** Test Matrix đã điền đủ kết quả + link bằng chứng, log đối chiếu `UTC ±5s` (kèm `Acct-Session-Id` nếu bật RADIUS) đã redaction, ảnh/video demo và danh sách lỗi + giới hạn của `hpe_instant_on`.
4. **Báo cáo cho PO:** Threat model mức PoC, sơ đồ dữ liệu mức PoC, đánh giá giới hạn & việc còn mở, cùng đề xuất kiến trúc & lộ trình MVP.

### Bốn nhóm Tiêu chí nghiệm thu cứng (Slide 11)
1. **Luồng thành công (Gate phần cứng thật AP22):** Trên **HPE Networking Instant On Access Point AP22 thật**, **3/3 OS (iOS, Android, Windows)** mở đúng portal và truy cập được Internet sau khi đồng ý (*`mock` chỉ hỗ trợ phát triển & `pytest`, không tính nghiệm thu*).
2. **Kiểm soát truy cập (Fail-Closed & Cô lập):** Từ chối, hết hạn phiên, request sai/Open Redirect/Replay và lỗi Portal/DB/RADIUS đều giữ chặn Internet (`400/403/503`, không redirect); mạng nội bộ, PostgreSQL và RADIUS `1812/1813` bị cô lập hoàn toàn khỏi Guest VLAN.
3. **Phiên & Dự án:** 2 cấu hình mẫu trả đúng trang chào theo ngữ cảnh; mỗi lượt test có dấu vết đối chiếu được giữa Portal (`audit_events`) và thiết bị mạng AP22 hoặc RADIUS (`UTC ±5s`, kèm `Acct-Session-Id` nếu dùng RADIUS).
4. **Tái lập & Ký duyệt:** `pytest` & `docker compose up/down` pass; một người khác dựng lại và demo thành công theo `README.md`; PO review bộ bằng chứng, tồn đọng và ký kết luận **Đạt** hoặc **Cần bổ sung**.
