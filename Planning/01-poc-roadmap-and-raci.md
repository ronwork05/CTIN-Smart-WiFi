# Lộ trình triển khai PoC (6–8 tuần) & Phân vai RACI — CTIN Smart WiFi V1.0

Tài liệu này cụ thể hóa kế hoạch nghiên cứu PoC 6–8 tuần cho mảng phần mềm, đồng bộ với mảng mạng (Network) và Project Owner (PO), dựa trên `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (Slide 2–3, 7–11) và các cập nhật kiến trúc/quy trình từ `Wifi Marketing solution for store_sent.pdf`.

---

## 1. Điều kiện khởi động (Entry Gate — Slide 7 & 12)

Đồng hồ **6–8 tuần** chỉ bắt đầu tính chính thức khi đáp ứng đủ **2 điều kiện bắt buộc**:
1. Nhóm nghiên cứu được cấp **quyền quản trị lab** đầy đủ (VM Linux, quyền cấu hình SSID/VLAN/Firewall và dashboard/controller AP).
2. Có ít nhất **1 trong 2 nền tảng thiết bị thật** (Cisco Meraki MR hoặc HPE Aruba Central AOS 10) sẵn sàng kết nối trong lab.

Ngay đầu Tuần 1, nhóm phải làm rõ 4 điểm chưa xác minh:
- Đối chiếu 2 tài liệu baseline gốc (**PRD/SRS** và **Product Backlog V1.0**) với phần tóm tắt trong kickoff.
- Kiểm tra thực trạng mã mẫu `v0.1.0-poc` từ Sprint 1 (ghi nhận tại thời điểm lập kế hoạch, repo mới chỉ có commit khởi tạo và `README.md` gốc, chưa có mã nguồn triển khai).
- Chốt số lượng nhân sự Dev tham gia thực tế (**1 Dev** hay **2 Dev**).
- Chốt bộ **2 cấu hình dự án mẫu giả lập** (dữ liệu hoàn toàn không phải dữ liệu thật của khách hàng).

---

## 2. Ranh giới phạm vi PoC — Chống trượt phạm vi (Scope Creep)

Tài liệu tham chiếu thương mại (`Wifi Marketing solution for store_sent.pdf`) mô tả hệ sinh thái **MVP/Production hoàn chỉnh**. Để bảo đảm hoàn thành đúng hạn **6–8 tuần**, PoC giữ nguyên phạm vi cốt lõi của Slide 3 và chỉ **chuẩn hóa dữ liệu/ranh giới module** để mở đường cho MVP.

| Nhóm tính năng / Kiến trúc | Trong phạm vi PoC (In-scope) | Ngoài phạm vi PoC (MVP / Production) |
| :--- | :--- | :--- |
| **Captive Portal (Delivery)** | 1 trang chào động theo ngữ cảnh dự án/điểm triển khai; thao tác **Đồng ý** hoặc **Từ chối**; cấp quyền theo phiên qua Nginx HTTPS 443 + FastAPI. | Portal Builder kéo thả; đa định dạng quảng cáo nâng cao (video streaming, minigame HTML5, survey phức tạp, agenda/lucky draw WiFi Event). |
| **Multi-project / Cho thuê theo dự án** | 2 cấu hình dự án mẫu giả lập; ánh xạ chính xác `(project_id, site_id)` theo thiết bị/điểm phát trên server. | Multi-tenant admin UI hoàn chỉnh, quy trình duyệt chiến dịch nhiều khâu, Smart Targeting theo ngày đặc biệt/nhân khẩu học. |
| **Tích hợp thiết bị & AAA** | Chạy thật và thu bằng chứng trên **Cisco Meraki MR** (EXCAP Click-through) và **HPE Aruba Central AOS 10** (External Captive Portal — Auth Text hoặc RADIUS 1812/1813 + Accounting); chuẩn hóa `Adapter Contract` + `Mock Adapter` (chỉ phục vụ dev). | Mở rộng thêm Ruckus, Ubiquiti, MikroTik, TP-Link, Meganet, Zebra; quản lý tập trung/giới hạn băng thông gói (2–2.5 Mbps/user) quy mô chuỗi. |
| **Dữ liệu & Báo cáo (Analytics)** | Lưu `portal_sessions` và `audit_events` trong PostgreSQL theo chuẩn sự kiện (`IMPRESSION`, `CONSENT`, `DECLINE`, `GRANT_INITIATED`, `EXPIRED`, `ERROR`) phục vụ đối chiếu log. | Giao diện Dashboard báo cáo real-time, bản đồ phân bố cửa hàng, thống kê New vs Return user, KPI multi-campaign, export Excel. |
| **Xác thực định danh & Marketing nâng cao** | Không thu thập PII thật; chỉ dùng thao tác Đồng ý/Từ chối và dữ liệu giả lập. | SMS OTP, Zalo OA follow, Facebook/TikTok Social Login, tích hợp CRM/POS, kho e-voucher, remarketing tự động, tính phí. |
| **Hạ tầng, Vận hành & SLA** | 1 VM Linux chạy Docker Compose (`Nginx + FastAPI + PostgreSQL`, thêm profile tùy chọn `--profile radius`), healthcheck cơ bản và kịch bản kiểm tra tài nguyên VM. | Cụm multi-VM HA/DR (HA Proxy, MongoDB, Redis, RabbitMQ, Elasticsearch, Kubernetes/Helm), NMS giám sát 1.000 điểm, trực SLA 24/7 (15 phút phần mềm / 4 giờ hạ tầng). |

---

## 3. Lộ trình chi tiết 4 chặng (6–8 tuần)

### Chặng 1 (Tuần 1–2): Chốt nền móng, Hợp đồng Adapter & Dựng Lab sẵn sàng

* **Tuần 1 — Khởi tạo hạ tầng phần mềm & Thiết kế dữ liệu:**
  * **Dev 1:**
    * Xác minh và tái chạy mã `v0.1.0-poc` (nếu nhận được từ nhóm Sprint 1) hoặc khởi tạo khung repo mới với Docker Compose: `nginx` (reverse proxy HTTPS 443), `fastapi-portal`, `postgres` (trên Docker private network không expose port ra ngoài) và profile tùy chọn `--profile radius` (FreeRADIUS) sẵn sàng bật khi cần.
    * Thiết kế **PostgreSQL Schema mức PoC** gồm `projects`, `deployment_sites`, `portal_sessions` (vòng đời `INIT -> CONSENTED / DECLINED -> GRANT_INITIATED -> EXPIRED / ERROR`) và `audit_events` (lót sẵn event types chuẩn cho cả đối chiếu log PoC lẫn tính `Impression / Click / CTR` ở MVP). Nạp dữ liệu mẫu cho 2 dự án giả lập.
    * Soạn thảo và chốt **Hợp đồng Adapter (`Adapter Contract`)** tách rời hoàn toàn logic lõi Portal khỏi đặc thù từng hãng (giữ interface đủ tổng quát để sau PoC mở rộng thêm các hãng khác như Ruckus/UniFi/MikroTik).
  * **Network:** Kiểm kê AP (model, firmware, license, chế độ quản lý), dựng topology lab (SSID/VLAN khách riêng, DHCP/DNS, firewall cô lập hoàn toàn mạng nội bộ, walled garden cho phép HTTPS 443 tới Lab VM).
  * **PO:** Bàn giao 2 tài liệu baseline gốc (PRD/SRS & Backlog V1.0), tháo gỡ quyền truy cập lab/dashboard thiết bị và duyệt bộ dữ liệu 2 dự án giả lập.

* **Tuần 2 — Lõi Portal, Mock Adapter & Xác minh AAA Aruba:**
  * **Dev 1:**
    * Hiện thực lõi FastAPI: resolve ngữ cảnh `(project, site)` từ DB (không tin tham số do trình duyệt gửi), kiểm tra whitelist đích cấp quyền chống Open Redirect, hiển thị trang chào theo dự án, xử lý Đồng ý/Từ chối/Hết hạn/Lỗi theo nguyên tắc **Fail-Closed**, structured JSON logging theo `session_id` và `timestamp_utc`.
    * Hiện thực **Mock Adapter** + bộ unit test tự động cho toàn bộ state machine.
    * Đồng bộ NTP/UTC trên Lab VM; kiểm tra cấu hình TLS/HTTPS qua Nginx để bảo đảm Captive Network Assistant (CNA) trên iOS/Android/Windows không chặn chứng chỉ.
  * **Network + Dev:** **Xác minh thực tế trên Aruba Central AOS 10 lab** xem `Auth Text` có hoạt động ổn định hay cấu hình yêu cầu bắt buộc `RADIUS`; xác nhận tắt mọi cấu hình *fail-open / bypass* trên AP; cùng nhau chốt **Ma trận kiểm thử (Test Matrix)**.

> **Mốc Review #1 (Cuối Tuần 2 — Gate "Lab sẵn sàng"):**
> - `docker compose up` chạy thông suốt trên Lab VM qua HTTPS 443; `Mock Adapter` pass toàn bộ unit/integration test cho Đồng ý, Từ chối, Hết hạn, Fail-Closed và 2 dự án mẫu.
> - Đã chọn xong nền tảng AP thật chạy trước ở Tuần 3, chốt phương án AAA cho Aruba (`Auth Text` hay `RADIUS`), và ký chốt `Adapter Contract` + `Test Matrix`.

---

### Chặng 2 (Tuần 3–4): Tích hợp thiết bị thật & Kiểm chứng đa hãng

> **Quy tắc điều phối theo nhân sự (Slide 8):** Nếu nhóm chỉ có **1 Dev**, phải hoàn thành trọn vẹn nền tảng #1 và qua **Mốc Review #2** mới được mở nhánh nền tảng #2. Nếu có **2 Dev**, Dev 2 có thể chuẩn bị cấu trúc khung Adapter #2 song song từ nửa cuối Tuần 3.

* **Tuần 3 — Tích hợp thực tế nền tảng #1 (ưu tiên Meraki MR EXCAP Click-through nếu lab sẵn trước):**
  * **Dev 1:**
    * Hiện thực **Adapter #1** (ví dụ `meraki`: parse tham số redirect từ AP, tra `deployment_sites`, whitelist host cấp quyền, ghi DB và trả HTTP redirect để trình duyệt khách gọi đích cấp quyền của Meraki).
    * Chạy kiểm thử trên **AP thật #1** cho các ca: (1) Đồng ý & có Internet trên cả 2 cấu hình dự án mẫu; (2) Từ chối giữ chặn Internet; (3) Hết hạn login session trên Portal & hết hạn phiên mạng trên AP; (4) Tamper URL / Request lỗi / dừng FastAPI hoặc PostgreSQL để chứng minh Fail-Closed và không lọt vào mạng nội bộ.
    * Thử nghiệm sớm trên 3 hệ điều hành **iOS, Android, Windows** và thực hiện đối chiếu log bước đầu giữa Portal và dashboard thiết bị.
  * **Network:** Cấu hình External Captive Portal, walled garden, session timeout và chính sách cách ly trên AP #1; xuất log AP cùng Dev đối chiếu; lưu bản sao cấu hình để rollback.

> **Mốc Review #2 (Cuối Tuần 3 — Gate "Luồng đầu tiên chạy thật"):**
> - Demo trực tiếp trên thiết bị thật #1: Mở trang chào 2 dự án mẫu, Đồng ý vào Internet, Từ chối/Hết hạn/Lỗi giữ chặn mạng, và đối chiếu được log Portal <-> thiết bị mạng. PO duyệt chuyển sang nền tảng #2.

* **Tuần 4 — Mở nhánh nền tảng #2 (HPE Aruba Central AOS 10):**
  * **Dev 1 / Dev 2:**
    * Hiện thực **Adapter #2 (`aruba`)** theo phương án đã xác minh ở Tuần 2:
      * *Nhánh A (`Auth Text`):* Xử lý luồng External Captive Portal gửi/chuyển hướng thông tin xác thực và kiểm chứng phản hồi Auth Text trực tiếp trên AOS 10.
      * *Nhánh B (`RADIUS`):* Bật `--profile radius` trong Docker Compose (chỉ lắng nghe UDP `1812` Auth và `1813` Accounting trên mạng quản trị lab, tuyệt đối tách khỏi Guest VLAN), kết nối trạng thái phiên với PostgreSQL và kiểm tra bản tin **RADIUS Accounting Start / Stop**.
    * Chạy kiểm thử luồng thành công, từ chối, hết hạn, lỗi và đối chiếu log sơ bộ trên Aruba AP thật.
  * **Network:** Cấu hình External Captive Portal / Auth Text / RADIUS & Accounting trên Aruba Central AOS 10; kiểm chứng lại ACL cô lập mạng nội bộ và lưu cấu hình rollback.
  * **PO:** Review tiến độ tuần; ra quyết định kịp thời nếu Aruba phát sinh vướng license/firmware hoặc cần chuyển phương thức AAA sang nhánh dự phòng.

---

### Chặng 3 (Tuần 5–6): Ma trận kiểm thử đầy đủ, Tái lập độc lập & Nghiệm thu PO

* **Tuần 5 — Chạy Ma trận 2 hãng × 3 OS & Gom bằng chứng:**
  * **Dev 1 / Dev 2 + Network:**
    * Thực thi trọn vẹn **Test Matrix** trên cả **Meraki MR** và **Aruba Central AOS 10** với đủ **3/3 OS (iOS, Android, Windows)**; ghi đầy đủ thông số môi trường (model AP, firmware, phiên bản OS, chế độ quản lý).
    * Thực hiện **Đối chiếu log (Log Reconciliation)** cho mọi ca kiểm thử giữa Portal/PostgreSQL và log AP/Controller/RADIUS (khớp theo `session_id`, `client_mac`, `ap_mac`, `timestamp_utc`, `Acct-Session-Id`).
    * Xử lý dứt điểm các lỗi tương thích CNA/TLS/redirect trên từng OS; chạy quy trình **ẩn dữ liệu nhạy cảm (redaction)** trên toàn bộ log và ảnh/video bằng chứng.
    * Tổng hợp **Ma trận hỗ trợ theo hãng**, **Giới hạn từng Adapter** và **Danh sách lỗi tồn đọng**.

* **Tuần 6 — Đóng gói tái lập, Báo cáo đề xuất MVP & Demo nghiệm thu:**
  * **Dev 1 / Dev 2:**
    * Đóng gói **Bản chạy tái lập**: gắn tag PoC trên Git, hoàn thiện cấu hình mẫu đã ẩn bí mật, bộ seed dữ liệu giả lập, kịch bản demo và `README.md` hướng dẫn dựng/dừng lab từng bước.
    * **Kiểm thử tái lập độc lập (bắt buộc theo Slide 11):** Một thành viên **không phải người viết chính** dựng lại toàn bộ hệ thống từ đầu trên VM sạch theo đúng `README.md` và chạy thành công kịch bản demo; chỉnh sửa ngay các bước thiếu rõ ràng trong tài liệu.
    * Hoàn thiện **Báo cáo gửi PO (Slide 10)** gồm: sơ đồ dữ liệu mức PoC, **Threat Model mức PoC**, đánh giá công sức tích hợp Meraki vs Aruba, và **Đề xuất kiến trúc & lộ trình MVP** (tổng hợp bài học từ mô hình PDF tham chiếu):
      1. Phân tích phương án đầu tư: *Tự phát triển nội bộ* vs *Thuê License (100.000 VNĐ/AP/tháng)* vs *White-label* dựa trên dữ liệu công sức tích hợp thực tế của PoC.
      2. Định vị bước tiếp theo theo quy trình 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`): sau khi PoC hoàn thành `Test Lab`, giai đoạn MVP nên mở **Pilot `Test Small size` tại 1 điểm triển khai thật** với người dùng thật trước khi nhân rộng chuỗi.
      3. Lộ trình tiến hóa từ PoC (`FastAPI + PostgreSQL`) sang kiến trúc **5 module MVP (`CMS / Delivery / Analytics / RADIUS / NMS`)** và quy trình nâng cấp chuẩn có cổng **UAT & Rollback**.
      4. Cảnh báo rủi ro chuyển sang MVP: tác động của **MAC Randomization** trên iOS/Android tới chỉ số *New vs Return customer* (cần định danh qua OTP/Zalo/Cookie) và yêu cầu tuân thủ bảo vệ dữ liệu cá nhân (PII) khi bắt đầu thu thập tên/SĐT.
  * **PO:** Thẩm định bộ bằng chứng, rà soát các điểm còn mở và chủ trì buổi nghiệm thu cuối PoC.

> **Mốc Review #3 (Cuối Tuần 6 — Gate "Demo nghiệm thu PoC"):**
> - Demo trực tiếp luồng thật, kiểm tra bài test tái lập độc lập theo README, rà soát 4 nhóm tiêu chí nghiệm thu & Gate đa hãng để PO ký kết luận **Đạt** hoặc **Cần bổ sung**.

---

### Chặng 4 (Tuần 7–8): Quỹ dự phòng có kiểm soát (Slide 9)

Chỉ kích hoạt Tuần 7–8 khi xảy ra một trong các tình huống sau và **phải được PO phê duyệt lại phạm vi + mốc cập nhật**:
- Chậm bàn giao phần cứng, license hoặc quyền quản trị lab từ đối tác/nội bộ.
- Aruba AOS 10 phải chuyển đổi phương thức AAA giữa chừng (ví dụ từ Auth Text sang RADIUS) kéo theo dựng lại dịch vụ và kiểm thử lại.
- Lỗi tương thích thiết bị đầu cuối / firmware buộc phải nâng cấp firmware AP hoặc tái thiết kế luồng redirect và chạy lại toàn bộ ma trận 3/3 OS.

---

## 4. Ma trận phân vai RACI (Slide 8)

Ký hiệu: **R** (*Responsible* — Thực thi chính) · **A** (*Accountable* — Phê duyệt/Chịu trách nhiệm cuối) · **C** (*Consulted* — Phối hợp/Tham vấn) · **I** (*Informed* — Cập nhật thông tin).

| Đầu việc chính | Dev 1 (Software Lead) | Dev 2 (nếu có) | Network | PO |
| :--- | :---: | :---: | :---: | :---: |
| Đối chiếu baseline, chốt phạm vi & Entry Gate | C | I | C | **A / R** |
| Thiết kế kiến trúc Portal, DB Schema, Adapter Contract | **R** | C | C | **A** |
| Dựng Lab VM (Docker Compose, Nginx HTTPS 443, PostgreSQL) | **R** | C | C | I |
| Topology lab, SSID/VLAN, Firewall cô lập, cấu hình AP & rollback | C | I | **R** | **A** |
| Adapter #1 (`meraki` hoặc hãng sẵn trước) & 2 dự án mẫu | **R** | C | C | I |
| Adapter #2 (`aruba`) & nhánh RADIUS (nếu dùng) | C (hoặc **R** nếu 1 Dev) | **R** | C | **A** (chốt AAA) |
| Thực thi Test Matrix (3/3 OS × 2 hãng) & đối chiếu log | **R** | **R** | **R** | I |
| Ẩn dữ liệu bằng chứng, tổng hợp lỗi & giới hạn hãng | **R** | **R** | C | I |
| Đóng gói repo/tag PoC & bài test tái lập độc lập theo README | C (viết README) | **R** (chạy thử) | C | **A** |
| Threat model PoC, báo cáo kết quả & đề xuất kiến trúc MVP | **R** | C | C | **A** |

---

## 5. Tổng hợp Hồ sơ bàn giao & Tiêu chí nghiệm thu (Slide 10 & 11)

### Bốn nhóm Hồ sơ bàn giao (Slide 10)
1. **Bản chạy tái lập:** Repository + tag PoC, cấu hình mẫu đã ẩn bí mật, dữ liệu giả lập (2 dự án mẫu), kịch bản demo và `README.md` dựng/dừng lab.
2. **Hồ sơ tích hợp:** Sơ đồ topology và luồng AAA, inventory lab (model/firmware/OS), `Adapter Contract`, cấu hình thiết bị mạng đã ẩn bí mật và quy trình rollback.
3. **Bộ bằng chứng:** Test Matrix đã điền đủ kết quả + link bằng chứng, log đối chiếu đã ẩn dữ liệu nhạy cảm, ảnh/video demo và danh sách lỗi + giới hạn từng adapter.
4. **Báo cáo cho PO:** Threat model mức PoC, sơ đồ dữ liệu mức PoC, đánh giá giới hạn & việc còn mở, cùng đề xuất kiến trúc & lộ trình MVP.

### Bốn nhóm Tiêu chí nghiệm thu cứng (Slide 11)
1. **Luồng thành công (Gate đa hãng):** Trên **cả Meraki MR thật và Aruba AOS 10 thật**, **3/3 OS (iOS, Android, Windows)** mở đúng portal và truy cập được Internet sau khi đồng ý (*Mô phỏng chỉ hỗ trợ phát triển, không tính nghiệm thu*).
2. **Kiểm soát truy cập (Fail-Closed & Cô lập):** Từ chối, hết hạn phiên, request sai và lỗi Portal/AAA đều giữ chặn Internet; mạng nội bộ bị cô lập hoàn toàn.
3. **Phiên & Dự án:** 2 cấu hình mẫu trả đúng trang chào theo ngữ cảnh; mỗi lượt test có dấu vết đối chiếu được giữa Portal và thiết bị mạng hoặc AAA.
4. **Tái lập & Ký duyệt:** Một người khác dựng lại và demo thành công theo `README.md`; PO review bộ bằng chứng, tồn đọng và ký kết luận **Đạt** hoặc **Cần bổ sung**.
