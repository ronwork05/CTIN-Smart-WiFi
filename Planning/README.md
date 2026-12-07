# Planning — CTIN Smart WiFi V1.0 (PoC 6–8 tuần)

Thư mục `Planning/` lưu trữ toàn bộ tài liệu định hướng, kiến trúc phần mềm, hợp đồng tích hợp thiết bị mạng, kế hoạch kiểm thử và quản trị rủi ro cho giai đoạn **PoC (Proof of Concept)** của dự án **CTIN Smart WiFi V1.0 — WiFi Marketing cho thuê theo dự án**.

Bộ tài liệu này được lập làm **cơ sở thống nhất trước khi triển khai mã nguồn** trên repository, bảo đảm mảng phần mềm (`Nginx + FastAPI Portal + PostgreSQL` trên Linux VM qua Docker Compose, tích hợp tùy chọn `RADIUS`) bám sát ranh giới PoC, chống trượt phạm vi (*scope creep*) và đáp ứng đầy đủ tiêu chí nghiệm thu đa hãng.

---

## Tài liệu nguồn tham chiếu

| STT | Tài liệu nguồn | Phạm vi sử dụng trong bộ Planning |
| :---: | :--- | :--- |
| 1 | `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (13 slide) | **Nguồn chốt phạm vi PoC:** Mục tiêu nghiên cứu, mô hình triển khai Lab VM, luồng captive portal, cơ chế Meraki MR & Aruba Central AOS 10, kế hoạch 6–8 tuần, phân công RACI, hồ sơ bàn giao và tiêu chí nghiệm thu (Gate đa hãng). |
| 2 | `Wifi Marketing solution for store_sent.pdf` (IWIFI PRO / Minh Anh MK / S-wifi, 35 trang) | **Nguồn tham chiếu mô hình thương mại & kiến trúc quy mô lớn:** Tham khảo kiến trúc 5 module (`CMS / Delivery / Analytics / RADIUS / NMS`), tách cổng `HTTPS 443` và `RADIUS 1812/1813`, quy trình triển khai 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`), mô hình kinh doanh `License` (100.000 VNĐ/AP/tháng) / `White-label` và quy trình phát hành UAT/Rollback. **Chỉ dùng để chuẩn hóa dữ liệu lót đường MVP và báo cáo đề xuất cho PO, không mở rộng phạm vi PoC.** |

---

## Mục lục tài liệu

| Tài liệu | Nội dung trọng tâm | Trạng thái |
| :--- | :--- | :--- |
| [01-poc-roadmap-and-raci.md](./01-poc-roadmap-and-raci.md) | Điều kiện khởi động (Entry Gate), ranh giới In-scope vs Out-of-scope, lộ trình chi tiết 4 chặng (Tuần 1–8), bảng phân vai RACI, 3 mốc Review và danh mục bàn giao PoC. | Draft - Chờ Review #1 |
| [02-architecture-and-data-model.md](./02-architecture-and-data-model.md) | Sơ đồ kiến trúc PoC & nhánh dự phòng RADIUS, sequence diagram luồng cấp/chặn Internet, ranh giới Control/Data Plane, PostgreSQL Schema (4 bảng cốt lõi + event model lót đường MVP), Threat Model PoC và định hướng MVP. | Draft - Chờ Review #1 |
| [03-adapter-contract.md](./03-adapter-contract.md) | Đặc tả giao diện `VendorAdapter` chuẩn hóa trong FastAPI, mô hình dữ liệu trao đổi, đặc tả chi tiết cho `meraki` (EXCAP Click-through), `aruba` (Auth Text vs RADIUS) và `mock`, cùng mẫu Ma trận hỗ trợ & giới hạn hãng. | Draft - Chờ Review #1 |
| [04-test-matrix-and-acceptance.md](./04-test-matrix-and-acceptance.md) | Mẫu Inventory thiết bị/lab, ma trận ca kiểm thử (3/3 OS × 2 hãng, multi-project, Fail-Closed, cách ly mạng nội bộ, tái lập README), quy trình đối chiếu & ẩn dữ liệu log, và checklist nghiệm thu cứng cho PO. | Draft - Chờ Review #1 |
| [05-assumptions-and-open-questions.md](./05-assumptions-and-open-questions.md) | Bảng theo dõi các giả định chưa xác minh từ kickoff & kiểm tra repo thực tế (baseline gốc, Auth Text vs RADIUS trên Aruba, mã `v0.1.0-poc`, nhân sự, TLS lab, bài toán Build vs License cho MVP) và Risk Register. | Draft - Chờ Review #1 |

---

## Nguyên tắc cập nhật tài liệu

1. Mọi thay đổi về **phạm vi PoC**, **phương thức AAA trên thiết bị**, hoặc kích hoạt **Tuần 7–8 (Dự phòng)** phải được **Project Owner (PO)** phê duyệt tại mốc review tuần tương ứng trước khi sửa mã nguồn.
2. Không lưu mật khẩu thật, API key, token, thông tin định danh cá nhân (PII) hay địa chỉ MAC/IP thật của thiết bị khách vào bất kỳ tài liệu nào trong thư mục `Planning/`. Toàn bộ ví dụ cấu hình dự án và thiết bị đều sử dụng dữ liệu giả lập.
