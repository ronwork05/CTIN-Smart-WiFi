# Planning — CTIN Smart WiFi V1.0 (PoC 6–8 tuần)

Thư mục `Planning/` lưu trữ toàn bộ tài liệu định hướng, kiến trúc phần mềm, hợp đồng tích hợp thiết bị mạng, kế hoạch kiểm thử và quản trị rủi ro cho giai đoạn **PoC (Proof of Concept)** của dự án **CTIN Smart WiFi V1.0 — WiFi Marketing cho thuê theo dự án**.

Bộ tài liệu này được lập làm **cơ sở thống nhất trước khi triển khai mã nguồn** trên repository, bảo đảm mảng phần mềm (`Nginx + FastAPI Portal + PostgreSQL` trên Linux VM qua Docker Compose, tích hợp tùy chọn `RADIUS`) bám sát ranh giới PoC, chống trượt phạm vi (*scope creep*) và đáp ứng đầy đủ tiêu chí nghiệm thu trên phần cứng thật (**HPE Networking Instant On Access Point AP22**).

---

## Tài liệu nguồn tham chiếu

| STT | Tài liệu nguồn | Phạm vi sử dụng trong bộ Planning |
| :---: | :--- | :--- |
| 1 | `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (13 slide) | **Nguồn tham chiếu định hướng PoC:** Mục tiêu nghiên cứu, mô hình triển khai Lab VM, luồng captive portal, kế hoạch 6–8 tuần, phân công RACI, hồ sơ bàn giao và tiêu chí nghiệm thu `3/3` OS trên phần cứng thật. *(Cập nhật chuẩn hóa phần cứng PoC: dùng **HPE Networking Instant On Access Point AP22** qua adapter `hpe_instant_on`, kèm `mock` chỉ dùng nội bộ dev/test).* |
| 2 | `Wifi Marketing solution for store_sent.pdf` (IWIFI PRO / Minh Anh MK / S-wifi, 35 trang) | **Nguồn tham chiếu mô hình thương mại & kiến trúc quy mô lớn:** Tham khảo kiến trúc 5 module (`CMS / Delivery / Analytics / RADIUS / NMS`), tách cổng `HTTPS 443` và `RADIUS 1812/1813`, quy trình triển khai 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`), mô hình kinh doanh `License` (100.000 VNĐ/AP/tháng) / `White-label` và quy trình phát hành UAT/Rollback. **Chỉ dùng để chuẩn hóa dữ liệu lót đường MVP và báo cáo đề xuất cho PO, không mở rộng phạm vi PoC.** |

---

## Mục lục tài liệu

| Tài liệu | Nội dung trọng tâm | Trạng thái |
| :--- | :--- | :--- |
| [01-poc-roadmap-and-raci.md](./01-poc-roadmap-and-raci.md) | Điều kiện khởi động (Entry Gate với AP22 thật), ranh giới In-scope vs Out-of-scope, lộ trình chi tiết 4 chặng (Tuần 1–8), bảng phân vai RACI, 3 mốc Review (khởi tạo code sau Review #1) và danh mục bàn giao PoC. | Draft - Chờ Review #1 |
| [02-architecture-and-data-model.md](./02-architecture-and-data-model.md) | Sơ đồ kiến trúc PoC trên AP22 & nhánh `--profile radius`, sequence diagram luồng cấp/chặn Internet Fail-Closed, ranh giới Control/Data Plane, PostgreSQL Schema (4 bảng cốt lõi + event model lót đường MVP), Threat Model PoC và định hướng MVP. | Draft - Chờ Review #1 |
| [03-adapter-contract.md](./03-adapter-contract.md) | Đặc tả giao diện `VendorAdapter` chuẩn hóa trong FastAPI (giữ nguyên contract & zero vendor branching), mô hình dữ liệu trao đổi, đặc tả chi tiết cho `hpe_instant_on` (**HPE Networking Instant On Access Point AP22**) và `mock` (dev/test only), cùng mẫu Ma trận hỗ trợ & giới hạn thiết bị. | Draft - Chờ Review #1 |
| [04-test-matrix-and-acceptance.md](./04-test-matrix-and-acceptance.md) | Mẫu Inventory thiết bị/lab AP22 (các thông số chờ xác minh thực tế & PO duyệt), ma trận ca kiểm thử (`3/3` OS trên AP22 thật, multi-project, Fail-Closed, cách ly Guest VLAN/mạng nội bộ, tái lập README), quy trình đối chiếu log (`UTC ±5s`, `Acct-Session-Id`) & ẩn dữ liệu, và checklist nghiệm thu cứng cho PO. | Draft - Chờ Review #1 |
| [05-assumptions-and-open-questions.md](./05-assumptions-and-open-questions.md) | Bảng theo dõi các hạng mục cần xác minh trên lab AP22 & PO phê duyệt (baseline gốc, firmware/chế độ quản lý & AAA trên Instant On AP22, khởi tạo code sau Review #1, nhân sự, VLAN/firewall/walled garden/TLS, ánh xạ 2 dự án mẫu), câu hỏi chiến lược MVP và Risk Register. | Draft - Chờ Review #1 |

---

## Nguyên tắc cập nhật tài liệu

1. Mọi thay đổi về **phạm vi PoC**, **phương thức AAA trên AP22**, **khởi tạo mã nguồn (`app/`, `tests/`, `nginx/`, `docker-compose.yml`)**, cập nhật **`PROJECT_CONTEXT` trên Google Drive**, hoặc kích hoạt **Tuần 7–8 (Dự phòng)** phải được **Project Owner (PO)** phê duyệt tại mốc Review #1 / review tuần tương ứng trước khi thực hiện.
2. Không chỉnh sửa các tài liệu tham chiếu hiện có trên Google Drive `CTIN/` (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`, `Wifi Marketing solution for store_sent.pdf`, `PROJECT_CONTEXT`) khi chưa có PO sign-off.
3. Không lưu `.env`, mật khẩu thật, API key, token, thông tin định danh cá nhân (PII) hay địa chỉ MAC/IP thật của thiết bị khách vào bất kỳ tài liệu hoặc commit nào trong repository. Toàn bộ ví dụ cấu hình dự án và thiết bị đều sử dụng dữ liệu giả lập.
