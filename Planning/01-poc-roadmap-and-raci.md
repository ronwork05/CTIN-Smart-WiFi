# Lộ trình triển khai PoC (6–8 tuần) & Phân vai RACI — CTIN Smart WiFi V1.0

Tài liệu này cụ thể hóa kế hoạch nghiên cứu PoC 6–8 tuần cho mảng phần mềm, đồng bộ với mảng mạng (Network) dưới cơ chế điều hành tập trung: **Chủ dự án / Reviewer tổng (PO)** là người giữ toàn quyền quyết định và là **Reviewer tổng duy nhất**; **Anh Nam** giữ vai trò **Hỗ trợ & Cố vấn mảng Network**, dựa trên `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (Slide 2–3, 7–11) và các cập nhật kiến trúc/quy trình từ `Wifi Marketing solution for store_sent.pdf`, đã chuẩn hóa thiết bị phần cứng mục tiêu PoC sang **HPE Networking Instant On Access Point AP22**.

---

## 1. Điều kiện khởi động (Entry Gate — Slide 7 & 12)

Đồng hồ **6–8 tuần** chỉ bắt đầu tính chính thức khi đáp ứng đủ **2 điều kiện bắt buộc** *(đã kích hoạt chính thức ngày **15/12/2026** theo xác nhận của Chủ dự án / Reviewer tổng)*:
1. Nhóm nghiên cứu được cấp **quyền quản trị lab** đầy đủ (Chủ dự án đã có toàn quyền SSH/Docker trên `ubuntu-docker-lab` và quyền Admin lưu cấu hình trên **HPE Instant On Cloud Portal** quản lý AP22; chỉ tham vấn Anh Nam — Cố vấn Network phần mạng/VLAN/DNS/Firewall/CA nội bộ không thể tự quyết).
2. Có thiết bị thật **HPE Networking Instant On Access Point AP22** (`CNTGKPP0G4`, firmware runtime `3.4.2.0`, uplink `CTIN-HCM-CORE.ctin.vn`) online và sẵn sàng kiểm thử trong lab.

Ngay đầu Tuần 1, 5 điểm khởi động đã được trình và **Chủ dự án / Reviewer tổng (PO) chốt đóng hoàn toàn tại Review #1 (15/12/2026)**:
- **Đối chiếu 2 tài liệu baseline gốc (`A-01` — Đã chốt 15/12/2026):** Đã lập chỉ mục & đối chiếu bộ `WMP_SRS_v1.0` gồm 16 tệp `.xlsx` tại `README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md`; Chủ dự án xác nhận `WMP_SRS_v1.0` chỉ làm **baseline định hướng Platform/MVP** (không mở rộng phạm vi PoC 6–8 tuần) và tạm dùng `FR to Task Mapping` trong `WMP_SRS_v1.0` làm đầu vào backlog tham chiếu.
- **Kiểm tra thực trạng mã mẫu `v0.1.0-poc` (`A-03` — Đã chốt 15/12/2026):** Sau khi **Chủ dự án / Reviewer tổng (PO)** phê duyệt Review #1 ngày 15/12/2026, nhánh `integration/poc-core` (`106/106` `pytest` passed) đã được hợp nhất vào `main` và gắn tag **`v0.1.0-poc`**, tiếp đó nhánh `feat/portal-url-lab-readiness` đã pass **`11/11` E2E Local CA** trên `ubuntu-docker-lab` và **`114/114` `pytest`** rồi hợp nhất lên **`main` (`620bee8`)** (đóng hoàn toàn `A-03`). Đồng thời AP22 `CNTGKPP0G4` / SKU `R4W02A` đã online trên HPE Instant On Cloud Portal (`3.4.2.0`, uplink `CTIN-HCM-CORE.ctin.vn`, `Type: External`), đo `T08` đã bắt được bộ query params redirect và PO phê duyệt **Nhánh A (`T09`)** trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** (**`122/122` `pytest` passed**; chưa merge `main`), còn thông số VLAN/IP/DNS/ACL/log Cloud Portal tiếp tục chờ xác minh lab và **chỉ tham vấn Cố vấn Network — Anh Nam khi gặp đặc thù hạ tầng mạng không thể tự quyết**.
- **Nhân sự Dev & ngày kích hoạt Entry Gate (`A-04` — Đã chốt 15/12/2026):** Chốt **1 Dev** (Chủ dự án + AI Collaborator) và **kích hoạt chính thức đồng hồ PoC 6–8 tuần từ ngày 15/12/2026**.
- **Chốt bộ 2 cấu hình dự án mẫu giả lập:** `proj-demo-a`, `proj-demo-b` (dữ liệu hoàn toàn không phải dữ liệu thật của khách hàng).
- **Chủ dự án / Reviewer tổng (PO) ký duyệt (`sign-off` — 15/12/2026):** Chuẩn hóa phần cứng mục tiêu PoC là **HPE Networking Instant On Access Point AP22** (`hpe_instant_on`) kèm `mock` adapter (chỉ dùng cho phát triển/kiểm thử cục bộ).

---

## 2. Ranh giới phạm vi PoC — Chống trượt phạm vi (Scope Creep)

Tài liệu tham chiếu thương mại (`Wifi Marketing solution for store_sent.pdf`) mô tả hệ sinh thái **MVP/Production hoàn chỉnh**. Để bảo đảm hoàn thành đúng hạn **6–8 tuần**, PoC giữ nguyên phạm vi cốt lõi của Slide 3 và chỉ **chuẩn hóa dữ liệu/ranh giới module** để mở đường cho MVP.

| Nhóm tính năng / Kiến trúc | Trong phạm vi PoC (In-scope) | Ngoài phạm vi PoC (MVP / Production) |
| :--- | :--- | :--- |
| **Captive Portal (Delivery)** | 1 trang chào động theo ngữ cảnh dự án/điểm triển khai; thao tác **Đồng ý** hoặc **Từ chối**; cấp quyền theo phiên qua Nginx HTTPS 443 + FastAPI. | Portal Builder kéo thả; đa định dạng quảng cáo nâng cao (video streaming, minigame HTML5, survey phức tạp, agenda/lucky draw WiFi Event). |
| **Multi-project / Cho thuê theo dự án** | 2 cấu hình dự án mẫu giả lập (`proj-demo-a`, `proj-demo-b`); ánh xạ chính xác `(project_id, site_id)` phía server qua bảng `deployment_sites`. | Multi-tenant admin UI hoàn chỉnh, quy trình duyệt chiến dịch nhiều khâu, Smart Targeting theo ngày đặc biệt/nhân khẩu học. |
| **Tích hợp thiết bị & AAA** | Chạy thật và thu bằng chứng trên **HPE Networking Instant On Access Point AP22** (`hpe_instant_on`, External Captive Portal — phương thức AAA / **RADIUS `1812/1813` + Accounting** theo kết quả xác minh lab AP22 & phê duyệt của Chủ dự án / Reviewer tổng); chuẩn hóa `VendorAdapter` Contract + `Mock Adapter` (`mock`, chỉ phục vụ phát triển & kiểm thử tự động nội bộ). | Mở rộng thêm các dòng/hãng khác (Ruckus, Ubiquiti/UniFi, MikroTik, TP-Link, Meganet, Zebra); quản lý tập trung/giới hạn băng thông gói (2–2.5 Mbps/user) quy mô chuỗi. |
| **Dữ liệu & Báo cáo (Analytics)** | Lưu `portal_sessions` và `audit_events` trong PostgreSQL theo chuẩn sự kiện (`IMPRESSION`, `CLICK` lót đường MVP CTR, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`) phục vụ đối chiếu log. | Giao diện Dashboard báo cáo real-time, bản đồ phân bố cửa hàng, thống kê New vs Return user, KPI multi-campaign, export Excel. |
| **Xác thực định danh & Marketing nâng cao** | Không thu thập PII thật; chỉ dùng thao tác Đồng ý/Từ chối và dữ liệu giả lập. | SMS OTP, Zalo OA follow, Facebook/TikTok Social Login, tích hợp CRM/POS, kho e-voucher, remarketing tự động, tính phí. |
| **Hạ tầng, Vận hành & SLA** | 1 VM Linux chạy Docker Compose (`Nginx + FastAPI + PostgreSQL`, thêm profile tùy chọn `--profile radius`), healthcheck cơ bản và kịch bản kiểm tra tài nguyên VM. | Cụm multi-VM HA/DR (HA Proxy, MongoDB, Redis, RabbitMQ, Elasticsearch, Kubernetes/Helm), NMS giám sát 1.000 điểm, trực SLA 24/7 (15 phút phần mềm / 4 giờ hạ tầng). |

---

## 3. Lộ trình chi tiết 4 chặng (6–8 tuần)

> **Quy tắc vận hành cổng REVIEW & phối hợp Network:**
> - **Cổng dừng REVIEW bắt buộc:** Tại mọi mốc/phần **REVIEW** (`Review #1`, `Review #2`, `Review #3` và các lượt review tuần/trung gian), agent và nhóm hỗ trợ **bắt buộc dừng và chờ Chủ dự án / Reviewer tổng (PO) xác nhận trực tiếp trước khi thực thi các bước tiếp theo** (trừ khi Chủ dự án chỉ định rõ cho phép tự chạy tiếp).
> - **Phân cấp xử lý & Tham vấn Network (Anh Nam):** Với các phần có thể tự xử lý hoặc đề xuất phương án chuẩn (phần mềm, cấu hình Docker/Nginx/FastAPI/RADIUS mẫu, checklist kiểm thử), phải trình bày rõ phương án để **Chủ dự án / Reviewer tổng tự duyệt và xử lý**. Chỉ đặt câu hỏi hoặc nhờ **Anh Nam (Hỗ trợ & Cố vấn Network)** xác nhận khi gặp các vấn đề đặc thù/thực tế hạ tầng mạng không thể tự quyết.

### Chặng 1 (Tuần 1–2): Chốt nền móng, Hợp đồng Adapter & Xác minh Lab AP22

* **Tuần 1 — Thiết kế dữ liệu, Hợp đồng Adapter & Kiểm kê Lab AP22:**
  * **Triển khai kỹ thuật (Dev / AI Collaborator):**
    * Kiểm tra hiện trạng repository (xác nhận `main` tại `5a51a47` chưa có `v0.1.0-poc` hay code ứng dụng; 2 nhánh chuẩn bị kỹ thuật `feat/poc-scaffold` và `feat/db-schema-and-adapter-contract` đã được tích hợp sạch lên nhánh `integration/poc-core` và giữ tách biệt khỏi `main` cho tới khi Chủ dự án xác nhận cổng dừng Review #1 — xem `CTIN/Reports/Report_09.12.26.S.md`).
    * Thiết kế và chuẩn bị **PostgreSQL 16+ Schema & Seed mức PoC** (`001_schema.sql`, `002_seed_demo.sql`, `PortalRepository`, `state_machine.py` đã dựng sẵn từ `feat/db-schema-and-adapter-contract` và hoàn chỉnh trên `integration/poc-core`) gồm `projects`, `deployment_sites`, `portal_sessions` (vòng đời `INIT -> CONSENTED / DECLINED -> GRANT_INITIATED -> EXPIRED / ERROR`, cập nhật nguyên tử `WHERE status = 'INIT' AND expires_at > NOW()` và hết hạn theo đồng hồ DB) và `audit_events` (lót sẵn event types `IMPRESSION`, `CLICK`, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR` + `idx_audit_events_analytics_ctr` cho cả đối chiếu log PoC lẫn tính `Impression / Click / CTR` ở MVP), kèm bộ seed idempotent cho `proj-demo-a` (`site-a-lab-01`) và `proj-demo-b` (`site-b-lab-02`).
    * Soạn thảo và chuẩn hóa **Hợp đồng Adapter (`VendorAdapter`)** cho `hpe_instant_on` (stub Fail-Closed, chưa điền thông số lab chưa xác minh) + `mock` (dev-only) cùng khung FastAPI/Nginx/Docker (`integration/poc-core`, **`106/106` `pytest` passed**), tách rời hoàn toàn logic lõi Portal khỏi đặc thù từng hãng (giữ interface đủ tổng quát để sau PoC mở rộng thêm các hãng khác như Ruckus/UniFi/MikroTik mà không sửa state machine lõi).
  * **Hỗ trợ & Cố vấn Network (Anh Nam — tham vấn đặc thù hạ tầng mạng thực tế):** Tư vấn và hỗ trợ xác nhận các phần đặc thù hạ tầng mạng không thể tự quyết cho **HPE Networking Instant On Access Point AP22** (SKU/revision, firmware thực tế, chế độ quản lý trên HPE Instant On Cloud Portal — `Private Network Mode` hay `Router Mode`), topology lab nội bộ (Guest SSID/VLAN riêng, DHCP/DNS — kèm `RFC 8908/8910` nếu hạ tầng lab bật, Firewall cô lập hoàn toàn mạng nội bộ/DB/RADIUS `1812/1813` theo `RFC 2865/2866`, `Allowed Domains` walled garden chỉ cho phép `HTTPS 443` tới Lab VM). Các phần cấu hình mẫu/checklist có thể tự đề xuất được tổng hợp để **Chủ dự án tự duyệt và xử lý**.
  * **Chủ dự án / Reviewer tổng (PO):** Giữ toàn quyền quyết định; tiếp nhận/đối chiếu 2 tài liệu baseline gốc (PRD/SRS & Backlog V1.0), điều phối quyền truy cập lab/HPE Instant On Cloud Portal, duyệt bộ dữ liệu 2 dự án giả lập và ký duyệt phạm vi phần cứng AP22.

* **Tuần 2 — Chuẩn bị Lab VM & Xác minh thực tế AP22 (Lab Verification):**
  * **Triển khai thực nghiệm (Chủ dự án + Dev/AI; tham vấn Cố vấn Network — Anh Nam khi cần):** **Xác minh thực tế trên lab AP22 (`lab-verified`)** các thông số thật: luồng External Captive Portal và phương thức AAA (RADIUS `UDP 1812/1813` + Accounting `Start`/`Interim-Update`/`Stop` theo `RFC 2865/2866` vs cơ chế browser-driven khả dụng trên firmware AP22; kiểm tra `RFC 8908/8910` nếu hạ tầng lab bật), tên tham số redirect thực tế, `Allowed Domains`, thời lượng session timeout, khả năng xuất log trên HPE Instant On Cloud Portal / AP22, và xác nhận tắt hoàn toàn mọi cấu hình *fail-open / bypass*. Các phần tự đo/đề xuất phương án chuẩn được tổng hợp để **Chủ dự án tự duyệt và xử lý**; chỉ hỏi/nhờ anh Nam xác nhận khi gặp vấn đề đặc thù hạ tầng mạng thực tế.
  * **Triển khai kỹ thuật (Dev / AI Collaborator):** **Đã xác minh điều kiện tiên quyết Lab VM Ubuntu (`ubuntu-docker-lab`):** Python `3.14.4` + `~/.venv`, `pytest 9.2.0`, Docker Engine `29.10.1` (non-root), Docker Compose `v5.8.1`, Git `2.53.0` và `timedatectl status` (`Time zone: Etc/UTC`, `NTP service: active`, `System clock synchronized: yes` cho đối chiếu log `±5s`); việc còn lại trước Review #1 là đề xuất phương án bổ sung thông số OS distro/CPU/RAM/Disk vào Inventory (`Planning/04`), đề xuất phương án chứng chỉ TLS/HTTPS qua Nginx bảo đảm Captive Network Assistant (CNA) trên iOS/Android/Windows không chặn, và hoàn thiện **Ma trận kiểm thử (`Test Matrix`)** trình **Chủ dự án / Reviewer tổng** duyệt (chỉ tham vấn Cố vấn Network nếu vướng DNS/VLAN/firewall lab).

> **Mốc Review #1 (Cổng dừng bắt buộc "Lab sẵn sàng & Chốt thiết kế" — Đã đóng hoàn toàn: PO Approved ngày 15/12/2026 cho `A-01`, `A-03`, `A-04`):**
> - **Chủ dự án / Reviewer tổng (PO)** đã ký duyệt đóng trọn vẹn Review #1 (`A-01` baseline `WMP_SRS_v1.0` định hướng MVP + `FR to Task Mapping` làm backlog tham chiếu + sign-off AP22; `A-03` hợp nhất `integration/poc-core` vào `main` gắn tag **`v0.1.0-poc`**, sau đó kiểm chứng pass **`11/11` Local CA E2E** trên `ubuntu-docker-lab` + **`114/114` `pytest`** và hợp nhất `feat/portal-url-lab-readiness` vào **`main` `620bee8`**; `A-04` chốt **1 Dev** & kích hoạt chính thức Entry Gate từ **15/12/2026** với toàn quyền SSH/Docker trên `ubuntu-docker-lab` và quyền Admin trên HPE Instant On Cloud Portal).
> - Sau Review #1, kết quả đo `T08` trên **HPE Networking Instant On AP22** (`CNTGKPP0G4`, `3.4.2.0`) và phê duyệt **Nhánh A (`T09`)** đã được triển khai trên nhánh riêng **`feat/ap22-branch-a-adapter-and-radius`** (**`122/122` `pytest`**, gồm `HpeInstantOnAdapter`, FreeRADIUS `UDP 1812/1813` và `scripts/reconcile_and_redact_logs.py`); nhánh này **dừng chờ hoàn tất kiểm chứng E2E `--profile radius` trên `ubuntu-docker-lab`, xác nhận hạ tầng VLAN/IP/ACL với Anh Nam (khi cần) và cổng dừng Review #2 / PO xác nhận** trước khi hợp nhất lên `main`.

---

### Chặng 2 (Tuần 3–4): Khởi tạo Codebase, Tích hợp AP22 thật & Hoàn thiện AAA / Fail-Closed

> **Quy tắc điều phối theo nhân sự (Slide 8):** Nếu nhóm chỉ có **1 Dev**, hoàn thiện lõi Portal + `mock` + `pytest` và luồng cơ bản trên **AP22 thật** trước (dừng qua Review #2) rồi mới mở rộng cấu hình/kiểm thử nâng cao cho RADIUS Accounting & xử lý CNA. Nếu có **2 Dev**, Dev 2 có thể chuẩn bị song song profile `--profile radius` (`FreeRADIUS`), kịch bản `pytest` mở rộng và script đối chiếu log/redaction từ giữa Tuần 3.

* **Tuần 3 — Hợp nhất Codebase (`app/`, `tests/`, `nginx/`, `docker-compose.yml`), `Mock Adapter` & Tích hợp AP22 thật:**
  * **Triển khai kỹ thuật (Dev / AI Collaborator):**
    * Hợp nhất sạch nhánh tích hợp `integration/poc-core` lên `main` theo phê duyệt Review #1 (đã hoàn tất gộp `feat/db-schema-and-adapter-contract` + `feat/poc-scaffold`, đồng bộ `app/routers/portal.py` và validator Fail-Closed cho `MAC_HASH_SECRET` ngoài `development`), và xác minh `docker compose up -d --build` / `down` chạy thông suốt trên container **PostgreSQL 16 (tự nạp `001_schema.sql` & `002_seed_demo.sql`) + Nginx HTTPS 443** thực tế (`edge_net` / `internal_db_net`).
    * Kiểm chứng lõi FastAPI + `PortalRepository`: resolve ngữ cảnh `(project_id, site_id)` từ DB `deployment_sites` (không tin tham số trình duyệt), kiểm tra `https` + `allowed_grant_hosts` chống Open Redirect, state machine nguyên tử `session_token` dùng 1 lần, Fail-Closed (`400/403/503`, không redirect khi lỗi), structured JSON logging chuẩn UTC (`session_id`, `timestamp_utc`, `hash_client_mac`), tuyệt đối không có `if vendor == ...` trong FastAPI.
    * Hoàn thiện kiểm thử **`Mock Adapter` (`mock`)** và chạy pass trọn bộ `pytest` hợp nhất (state machine nguyên tử, Open Redirect, Fail-Closed, AST zero vendor branching và 2 dự án mẫu) trên cả môi trường container PostgreSQL 16 thật.
    * Hiện thực **`hpe_instant_on` Adapter** theo đúng thông số đã xác minh thực tế trên AP22 lab và được Chủ dự án duyệt; trình phương án chạy kiểm thử trên **HPE Networking Instant On AP22 thật** cho các ca: (1) Đồng ý & có Internet trên cả `proj-demo-a` và `proj-demo-b`; (2) Từ chối giữ chặn Internet; (3) Hết hạn login session trên Portal & hết hạn phiên mạng trên AP22; (4) Tamper URL / Open Redirect / Replay / dừng FastAPI hoặc PostgreSQL để chứng minh Fail-Closed và cô lập mạng nội bộ; (5) Sanity check sớm trên **iOS, Android, Windows**.
  * **Hỗ trợ & Cố vấn Network (Anh Nam — khi gặp đặc thù hạ tầng mạng thực tế):** Hỗ trợ/tư vấn các điểm đặc thù hạ tầng mạng cho External Captive Portal, `Allowed Domains`, session timeout, ACL cô lập Guest VLAN trên AP22/Firewall, xuất log thiết bị khi cần đối chiếu và phương án lưu cấu hình rollback đã ẩn bí mật; mọi phần tự xử lý được trình **Chủ dự án tự duyệt và thực hiện**.

> **Mốc Review #2 (Cuối Tuần 3 — Cổng dừng bắt buộc "Luồng AP22 thật đầu tiên"):**
> - **Dừng chờ Chủ dự án / Reviewer tổng (PO) xác nhận:** Demo trực tiếp trên **HPE Networking Instant On AP22 thật**: mở trang chào 2 dự án mẫu, Đồng ý vào Internet, Từ chối/Hết hạn/Lỗi giữ chặn mạng, và đối chiếu được log bước đầu giữa Portal <-> thiết bị mạng.
> - **Quy tắc thực thi:** Agent/nhóm hỗ trợ **dừng và chờ Chủ dự án / Reviewer tổng xác nhận** tại Review #2 trước khi chuyển sang bước hoàn thiện AAA/RADIUS & chạy full ma trận `3/3` OS ở Tuần 4–5 (trừ khi Chủ dự án chỉ định rõ tự chạy tiếp).

* **Tuần 4 — Hoàn thiện AAA / RADIUS Accounting (`--profile radius`) & Tinh chỉnh CNA:**
  * **Triển khai kỹ thuật (Dev 1 / Dev 2):**
    * Nếu phương án AAA được Chủ dự án duyệt dùng RADIUS: kích hoạt và hoàn thiện profile `--profile radius` (`FreeRADIUS` chỉ lắng nghe UDP `1812` Auth và `1813` Accounting trên mạng quản trị lab, tuyệt đối chặn từ Guest VLAN), đồng bộ trạng thái phiên với PostgreSQL và kiểm chứng cặp bản tin **RADIUS Accounting `Start` / `Stop`** kèm **`Acct-Session-Id`**.
    * Xử lý các tinh chỉnh về CNA redirect, TLS header và timeout trên **AP22 thật**.
  * **Hỗ trợ & Cố vấn Network (Anh Nam — khi cần xác nhận hạ tầng):** Tư vấn/kiểm chứng các điểm đặc thù về ACL cô lập mạng nội bộ (chặn Guest VLAN truy cập `UDP 1812/1813`, DB port, SSH VM, IP quản trị AP22) và quy trình rollback cấu hình thiết bị mạng lab nếu không thể tự kiểm chứng phía phần mềm.
  * **Chủ dự án / Reviewer tổng (PO):** Review tiến độ tuần (agent dừng chờ xác nhận tại các điểm review); trực tiếp duyệt phương án xử lý hoặc điều chỉnh cấu hình AAA nếu AP22 phát sinh giới hạn firmware/log.

---

### Chặng 3 (Tuần 5–6): Ma trận kiểm thử đầy đủ, Tái lập độc lập & Nghiệm thu tổng

* **Tuần 5 — Chạy Ma trận `3/3` OS trên AP22 thật & Gom bằng chứng:**
  * **Triển khai kỹ thuật (Dev / AI Collaborator, dưới điều phối của Chủ dự án; tham vấn Cố vấn Network — Anh Nam khi phát sinh vấn đề đặc thù hạ tầng mạng):**
    * Thực thi trọn vẹn **Test Matrix** trên **HPE Networking Instant On Access Point AP22 thật** với đủ **3/3 OS (iOS, Android, Windows)**; ghi đầy đủ thông số môi trường thực tế (`lab-verified`: model/SKU AP22, firmware, chế độ quản lý, phiên bản OS).
    * Thực hiện **Đối chiếu log (Log Reconciliation)** cho mọi ca kiểm thử giữa Portal/PostgreSQL và log HPE Instant On Cloud Portal / AP22 / FreeRADIUS (khớp theo `session_id`, `client_mac_hash`/`client_mac`, `ap_mac`, `timestamp_utc` trong ngưỡng **`±5s`**, cộng thêm **`Acct-Session-Id`** nếu bật RADIUS Accounting).
    * Xử lý dứt điểm các lỗi tương thích CNA/TLS/redirect trên từng OS (đề xuất phương án chuẩn trình Chủ dự án duyệt; chỉ tham vấn anh Nam khi vướng hạ tầng mạng); chạy quy trình **ẩn dữ liệu nhạy cảm (redaction)** trên toàn bộ log và ảnh/video bằng chứng.
    * Tổng hợp **Ma trận hỗ trợ & Giới hạn Adapter `hpe_instant_on`** và **Danh sách lỗi tồn đọng**.

* **Tuần 6 — Đóng gói tái lập, Báo cáo đề xuất MVP & Demo nghiệm thu:**
  * **Triển khai kỹ thuật (Dev / AI Collaborator & Dev hỗ trợ nếu có):**
    * Đóng gói **Bản chạy tái lập**: đề xuất phương án gắn tag PoC trên Git, hoàn thiện cấu hình mẫu đã ẩn bí mật, bộ seed dữ liệu giả lập, kịch bản demo và `README.md` hướng dẫn dựng/dừng lab từng bước trình **Chủ dự án / Reviewer tổng** duyệt.
    * **Kiểm thử tái lập độc lập (bắt buộc theo Slide 11):** Một thành viên **không phải người viết chính** dựng lại toàn bộ hệ thống từ đầu trên Ubuntu VM sạch theo đúng `README.md` (`docker compose up/down`, `pytest`, `timedatectl status`) và chạy thành công kịch bản demo; chỉnh sửa ngay các bước thiếu rõ ràng trong tài liệu.
    * Hoàn thiện **Báo cáo gửi Chủ dự án / Reviewer tổng (PO) (Slide 10)** gồm: sơ đồ dữ liệu mức PoC, **Threat Model mức PoC**, đánh giá công sức tích hợp **HPE Networking Instant On AP22** & chi phí mở rộng sang các hãng khác, và **Đề xuất kiến trúc & lộ trình MVP** (tổng hợp bài học từ mô hình PDF tham chiếu):
      1. Phân tích phương án đầu tư: *Tự phát triển nội bộ* vs *Thuê License (100.000 VNĐ/AP/tháng)* vs *White-label* dựa trên dữ liệu công sức tích hợp thực tế của PoC.
      2. Định vị bước tiếp theo theo quy trình 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`): sau khi PoC hoàn thành `Test Lab` trên AP22, giai đoạn MVP nên mở **Pilot `Test Small size` tại 1 điểm triển khai thật** với người dùng thật trước khi nhân rộng chuỗi.
      3. Lộ trình tiến hóa từ PoC (`FastAPI + PostgreSQL`) sang kiến trúc **5 module MVP (`CMS / Delivery / Analytics / RADIUS / NMS`)** và quy trình nâng cấp chuẩn có cổng **UAT & Rollback**.
      4. Cảnh báo rủi ro chuyển sang MVP: tác động của **MAC Randomization** trên iOS/Android tới chỉ số *New vs Return customer* (cần định danh qua OTP/Zalo/Cookie) và yêu cầu tuân thủ bảo vệ dữ liệu cá nhân (PII) khi bắt đầu thu thập tên/SĐT.
  * **Chủ dự án / Reviewer tổng (PO):** Là **Reviewer tổng duy nhất** thẩm định bộ bằng chứng, rà soát các điểm còn mở và chủ trì quyết định nghiệm thu cuối PoC.

> **Mốc Review #3 (Cuối Tuần 6 — Cổng dừng bắt buộc "Demo nghiệm thu PoC"):**
> - **Dừng chờ Chủ dự án / Reviewer tổng duy nhất xác nhận:** Demo trực tiếp luồng thật trên **Instant On AP22**, kiểm tra bài test tái lập độc lập theo `README.md`, rà soát 4 nhóm tiêu chí nghiệm thu & Gate `3/3` OS. Agent/nhóm hỗ trợ **dừng chờ Chủ dự án ký kết luận Đạt hoặc Cần bổ sung** trước khi đóng PoC hoặc thực thi các bước tiếp theo.

---

### Chặng 4 (Tuần 7–8): Quỹ dự phòng có kiểm soát (Slide 9)

Chỉ kích hoạt Tuần 7–8 khi xảy ra một trong các tình huống sau và **bắt buộc phải dừng chờ Chủ dự án / Reviewer tổng (PO) xác nhận phê duyệt lại phạm vi + mốc cập nhật trước khi thực thi**:
- Chậm bàn giao phần cứng **AP22**, quyền **HPE Instant On Cloud Portal** hoặc quyền quản trị lab từ đối tác/nội bộ.
- Phải điều chỉnh hoặc chuyển đổi phương thức AAA / **RADIUS Accounting** trên **AP22** giữa chừng kéo theo dựng lại cấu hình và chạy lại kiểm thử đối chiếu log.
- Lỗi tương thích thiết bị đầu cuối / CNA / firmware buộc phải nâng cấp firmware AP22 hoặc tái thiết kế luồng redirect và chạy lại toàn bộ ma trận `3/3` OS.

---

## 4. Ma trận phân vai RACI (Cập nhật từ Slide 8)

> **Ghi chú quản trị:** Bảng RACI dưới đây điều chỉnh từ bản khởi tạo Slide 8 để phản ánh đúng cơ chế ra quyết định tập trung hiện tại: **Chủ dự án / Reviewer tổng (PO)** giữ toàn quyền quyết định và là **Reviewer tổng duy nhất** (dừng chờ xác nhận ở mọi điểm REVIEW, trực tiếp duyệt và xử lý các phần tự quyết được); **Anh Nam** giữ vai trò **Hỗ trợ & Cố vấn mảng Network**, chỉ tham vấn/nhờ xác nhận khi gặp các vấn đề đặc thù/thực tế hạ tầng mạng không thể tự quyết.

Ký hiệu: **R** (*Responsible* — Thực thi chính) · **A** (*Accountable* — Toàn quyền quyết định & Reviewer tổng) · **C** (*Consulted* — Hỗ trợ/Tham vấn chuyên môn khi cần) · **I** (*Informed* — Cập nhật thông tin).

| Đầu việc chính | Chủ dự án / Reviewer tổng (PO) | Triển khai kỹ thuật (Dev / AI Collaborator) | Dev hỗ trợ / Kiểm chứng độc lập (nếu có) | Hỗ trợ & Cố vấn Network (Anh Nam) |
| :--- | :---: | :---: | :---: | :---: |
| Đối chiếu baseline, chốt phạm vi AP22 & kích hoạt Entry Gate | **A / R** | C (đề xuất phương án) | I | C (khi cần kiểm tra thực tế hạ tầng lab) |
| Thiết kế kiến trúc Portal, DB Schema, Adapter Contract | **A** (duyệt & quyết định) | **R** | C | C (khi cần đối chiếu đặc thù mạng) |
| Chuẩn bị, hợp nhất mã nguồn (`app/`, `tests/`, `nginx/`, `docker-compose.yml`) & `Mock Adapter` lên `main` (sau cổng dừng Review #1) | **A** (xác nhận Review #1) | **R** | C | I |
| Topology lab, Guest SSID/VLAN, Firewall cô lập, `Allowed Domains`, cấu hình AP22 & rollback | **A / R** (duyệt & tự xử lý phần chuẩn) | C (đề xuất cấu hình/checklist) | I | **C** (hỗ trợ & cố vấn đặc thù hạ tầng mạng thực tế) |
| Adapter `hpe_instant_on` (**Instant On AP22**), 2 dự án mẫu & nhánh RADIUS (`--profile radius`, nếu bật) | **A** (chốt phương án AAA) | **R** | C (hoặc **R** phần RADIUS/test nếu có) | C (giải đáp/xác nhận thông số mạng AP22 thực tế khi cần) |
| Thực thi Test Matrix (`3/3` OS trên AP22 thật) & đối chiếu log `UTC ±5s` | **A** (giám sát & duyệt cổng Review #2/#3) | **R** | **R** | C (hỗ trợ khi phát sinh vướng mắc mạng/log AP22) |
| Ẩn dữ liệu bằng chứng (`redaction`), tổng hợp lỗi & giới hạn AP22 | **A** | **R** | **R** | I (hoặc C nếu liên quan cấu hình mạng) |
| Đóng gói repo/tag PoC & bài test tái lập độc lập theo `README.md` | **A** (duyệt tag & nghiệm thu) | C (viết `README.md`, đóng gói) | **R** (chạy kiểm thử độc lập) | I |
| Threat model PoC, báo cáo kết quả & đề xuất kiến trúc MVP | **A** (Reviewer tổng duyệt kết luận) | **R** | C | C (khi cần góp ý khía cạnh Network) |

---

## 5. Tổng hợp Hồ sơ bàn giao & Tiêu chí nghiệm thu (Slide 10 & 11)

### Bốn nhóm Hồ sơ bàn giao (Slide 10)
1. **Bản chạy tái lập:** Repository + tag PoC, cấu hình mẫu đã ẩn bí mật, dữ liệu giả lập (2 dự án mẫu `proj-demo-a` & `proj-demo-b`), kịch bản demo và `README.md` dựng/dừng lab.
2. **Hồ sơ tích hợp:** Sơ đồ topology và luồng AAA trên AP22, inventory lab (`lab-verified`: model/firmware/chế độ quản lý/OS), `Adapter Contract`, cấu hình thiết bị mạng đã ẩn bí mật và quy trình rollback.
3. **Bộ bằng chứng:** Test Matrix đã điền đủ kết quả + link bằng chứng, log đối chiếu `UTC ±5s` (kèm `Acct-Session-Id` nếu bật RADIUS) đã redaction, ảnh/video demo và danh sách lỗi + giới hạn của `hpe_instant_on`.
4. **Báo cáo cho Chủ dự án / Reviewer tổng (PO):** Threat model mức PoC, sơ đồ dữ liệu mức PoC, đánh giá giới hạn & việc còn mở, cùng đề xuất kiến trúc & lộ trình MVP.

### Bốn nhóm Tiêu chí nghiệm thu cứng (Slide 11)
1. **Luồng thành công (Gate phần cứng thật AP22):** Trên **HPE Networking Instant On Access Point AP22 thật**, **3/3 OS (iOS, Android, Windows)** mở đúng portal và truy cập được Internet sau khi đồng ý (*`mock` chỉ hỗ trợ phát triển & `pytest`, không tính nghiệm thu*).
2. **Kiểm soát truy cập (Fail-Closed & Cô lập):** Từ chối, hết hạn phiên, request sai/Open Redirect/Replay và lỗi Portal/DB/RADIUS đều giữ chặn Internet (`400/403/503`, không redirect); mạng nội bộ, PostgreSQL và RADIUS `1812/1813` bị cô lập hoàn toàn khỏi Guest VLAN.
3. **Phiên & Dự án:** 2 cấu hình mẫu trả đúng trang chào theo ngữ cảnh; mỗi lượt test có dấu vết đối chiếu được giữa Portal (`audit_events`) và thiết bị mạng AP22 hoặc RADIUS (`UTC ±5s`, kèm `Acct-Session-Id` nếu dùng RADIUS).
4. **Tái lập & Ký duyệt:** `pytest` & `docker compose up/down` pass; một người khác dựng lại và demo thành công theo `README.md`; tại cổng dừng Review #3, **Chủ dự án / Reviewer tổng (PO)** trực tiếp review bộ bằng chứng, tồn đọng và xác nhận kết luận **Đạt** hoặc **Cần bổ sung**.
