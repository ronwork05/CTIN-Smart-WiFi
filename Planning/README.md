# Planning — CTIN Smart WiFi V1.0 (PoC 6–8 tuần)

Thư mục `Planning/` lưu trữ toàn bộ tài liệu định hướng, kiến trúc phần mềm, hợp đồng tích hợp thiết bị mạng, kế hoạch kiểm thử và quản trị rủi ro cho giai đoạn **PoC (Proof of Concept)** của dự án **CTIN Smart WiFi V1.0 — WiFi Marketing cho thuê theo dự án**.

Bộ tài liệu này được lập làm **cơ sở thống nhất trước khi triển khai mã nguồn** trên repository, bảo đảm mảng phần mềm (`Nginx + FastAPI Portal + PostgreSQL` trên Linux VM qua Docker Compose, tích hợp tùy chọn `RADIUS`) bám sát ranh giới PoC, chống trượt phạm vi (*scope creep*) và đáp ứng đầy đủ tiêu chí nghiệm thu trên phần cứng thật (**HPE Networking Instant On Access Point AP22**).

---

## Tài liệu nguồn tham chiếu

| STT | Tài liệu nguồn | Phạm vi sử dụng trong bộ Planning |
| :---: | :--- | :--- |
| 1 | `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (13 slide) | **Nguồn tham chiếu định hướng PoC:** Mục tiêu nghiên cứu, mô hình triển khai Lab VM, luồng captive portal, kế hoạch 6–8 tuần, phân công RACI, hồ sơ bàn giao và tiêu chí nghiệm thu `3/3` OS trên phần cứng thật. *(Cập nhật chuẩn hóa phần cứng PoC: dùng **HPE Networking Instant On Access Point AP22** qua adapter `hpe_instant_on`, kèm `mock` chỉ dùng nội bộ dev/test).* |
| 2 | `Wifi Marketing solution for store_sent.pdf` (IWIFI PRO / Minh Anh MK / S-wifi, 35 trang) | **Nguồn tham chiếu mô hình thương mại & kiến trúc quy mô lớn:** Tham khảo kiến trúc 5 module (`CMS / Delivery / Analytics / RADIUS / NMS`), tách cổng `HTTPS 443` và `RADIUS 1812/1813`, quy trình triển khai 5 bước (`Brief -> Test Lab -> Test Small size -> Test Regional -> Connection`), mô hình kinh doanh `License` (100.000 VNĐ/AP/tháng) / `White-label` và quy trình phát hành UAT/Rollback. **Chỉ dùng để chuẩn hóa dữ liệu lót đường MVP và báo cáo đề xuất cho PO, không mở rộng phạm vi PoC.** |
| 3 | `Docs for Research/` & `README/WMP_SRS_v1.0/` trên Google Drive (`CTIN_SmartWiFi_Network_Fundamentals_and_AP22_Flow.md`, `RFC 2865`, `RFC 2866`, `RFC 8908`, `RFC 8910`; `README/WMP_SRS_v1.0/` [16 `.xlsx` + `WMP_SRS_v1.0_Structure_and_Summary.md`]) | **Chuẩn giao thức, nền tảng mạng AP22 & Baseline định hướng MVP:** Chuẩn hóa giao thức RADIUS Auth/Accounting (`UDP 1812/1813`: `Start`/`Interim-Update`/`Stop`, `Acct-Session-Id`), Captive Portal API (`RFC 8908`), DHCP Option 114 / IPv6 RA Option 37 (`RFC 8910`) và nền tảng 6 cơ chế mạng cho AP22; cùng bộ **`WMP_SRS_v1.0`** (1 `SL_SRS-WMP` + 15 `FL_SRS`, v1.0 `08/12/2026`, `Draft for review`, `Reviewer/Confirm: TBD`, `TBD-01..TBD-07`) tại `README/WMP_SRS_v1.0/` và bản chỉ mục `README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md` làm **baseline định hướng Platform/MVP (chỉ đọc, không mở rộng phạm vi PoC)**. |
| 4 | `Reports/CTIN_AP22_4_Component_Flow.png`, `Reports/Report_08.12.26.md` & `Reports/Report_09.12.26.S.md` | **Sơ đồ luồng & báo cáo tiến độ:** Sơ đồ luồng 4 thành phần / 4 chặng / 13 bước trên AP22; báo cáo chuẩn hóa AP22 (`Report_08.12.26.md`) và **báo cáo bổ sung ngày 09/12/2026 (`Report_09.12.26.S.md` — kế thừa `Report_09.12.26.md`, rà soát repo, chỉ mục `WMP_SRS_v1.0`, nhánh `integration/poc-core` và trạng thái Review #1)** *(lưu ý: `Reports/Report_07.12.26.md` là bản lưu lịch sử ngày 07/12 trước khi chuẩn hóa AP22)*. |
| 5 | `README/PROJECT_CONTEXT.md` & `Hướng Dẫn Thiết Lập Môi Trường & Làm Việc Với CTIN-Smart-WiFi.md` | **Ngữ cảnh sống & hướng dẫn vận hành Lab VM:** Tài liệu ngữ cảnh dự án sống và hướng dẫn thiết lập/vận hành máy ảo Lab Ubuntu (`ubuntu-docker-lab`). |

---

## Mục lục tài liệu

| Tài liệu | Nội dung trọng tâm | Trạng thái |
| :--- | :--- | :--- |
| [01-poc-roadmap-and-raci.md](./01-poc-roadmap-and-raci.md) | Điều kiện khởi động (Entry Gate với AP22 thật), ranh giới In-scope vs Out-of-scope, lộ trình chi tiết 4 chặng (Tuần 1–8), bảng phân vai RACI, 3 mốc Review (khởi tạo code sau Review #1) và danh mục bàn giao PoC. | Draft - Chờ Review #1 |
| [02-architecture-and-data-model.md](./02-architecture-and-data-model.md) | Sơ đồ kiến trúc PoC trên AP22 & nhánh `--profile radius`, sequence diagram luồng cấp/chặn Internet Fail-Closed, ranh giới Control/Data Plane, PostgreSQL Schema (4 bảng cốt lõi + event model lót đường MVP), Threat Model PoC và định hướng MVP. | Draft - Chờ Review #1 |
| [03-adapter-contract.md](./03-adapter-contract.md) | Đặc tả giao diện `VendorAdapter` chuẩn hóa trong FastAPI (giữ nguyên contract & zero vendor branching), mô hình dữ liệu trao đổi, đặc tả chi tiết cho `hpe_instant_on` (**HPE Networking Instant On Access Point AP22**) và `mock` (dev/test only), cùng mẫu Ma trận hỗ trợ & giới hạn thiết bị. | Draft - Chờ Review #1 |
| [04-test-matrix-and-acceptance.md](./04-test-matrix-and-acceptance.md) | Mẫu Inventory thiết bị/lab AP22 (các thông số chờ xác minh thực tế & PO duyệt), ma trận ca kiểm thử (`3/3` OS trên AP22 thật, multi-project, Fail-Closed, cách ly Guest VLAN/mạng nội bộ, tái lập README), quy trình đối chiếu log (`UTC ±5s`, `Acct-Session-Id`) & ẩn dữ liệu, và checklist nghiệm thu cứng cho PO. | Draft - Chờ Review #1 |
| [05-assumptions-and-open-questions.md](./05-assumptions-and-open-questions.md) | Bảng theo dõi các hạng mục cần xác minh trên lab AP22 & PO phê duyệt (baseline gốc, firmware/chế độ quản lý & AAA trên Instant On AP22, khởi tạo code sau Review #1, nhân sự, VLAN/firewall/walled garden/TLS, ánh xạ 2 dự án mẫu), câu hỏi chiến lược MVP và Risk Register. | Draft - Chờ Review #1 |

> **Phạm vi bao phủ của 5 tệp `Planning/` (giữ cấu trúc tối giản, không tách tệp `06` trước Review #1):**
> - Ranh giới tiến hóa từ PoC -> MVP đối chiếu `WMP_SRS_v1.0` đã được lồng gọn đúng vai trò tại `01` (scope & đề xuất MVP W6), `02` (5 module & ánh xạ thực thể dữ liệu), `03` (ánh xạ 6 hàm PoC -> 12 hàm SDK `FL_SRS-ADP`) và `05` (phân bổ `TBD-01..07` & 4 câu hỏi chiến lược MVP), đồng hành cùng tệp chỉ mục `README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md` trên Drive.
> - Quy trình đối chiếu log `UTC ±5s` & 5 bước redaction đã nằm trong `04` (phần thao tác Lab VM đã có tại `Hướng Dẫn Thiết Lập Môi Trường & Làm Việc Với CTIN-Smart-WiFi.md` trên Drive). Runbook triển khai/rollback AP22 thật chỉ tách thành tài liệu bàn giao ở Tuần 3–6 sau khi xác minh xong `A-02`, `A-05`, `A-06` tại lab.

> **Cập nhật trạng thái nhánh & cổng duyệt ngày 09/12/2026 (`CTIN/Reports/Report_09.12.26.S.md`):** Bộ tài liệu rà soát trước phiên họp Review #1 (`README/WMP_SRS_v1.0/WMP_SRS_v1.0_Structure_and_Summary.md`, `Report_09.12.26.md` / `Report_09.12.26.S.md` và Phiếu chốt quyết định PO Mục 2.2 cho `A-01`, `A-03`, `A-04`) **đã gửi PO rà soát — chưa ký duyệt xong**. Nhánh `main` (`5a51a47`) giữ nguyên trạng thái `Draft — Chờ Review #1 / PO Approval`, chưa chứa mã nguồn ứng dụng và chưa gắn tag `v0.1.0-poc`. Hai nhánh chuẩn bị kỹ thuật (`feat/poc-scaffold` tại `ac6dffd`, `feat/db-schema-and-adapter-contract` tại `cc69917`) đã được tích hợp sạch lên nhánh **`integration/poc-core`** (`106/106` `pytest` passed trên SQLite cục bộ), đang chờ **PO phê duyệt Review #1** trước khi hợp nhất vào `main` và chạy E2E trên `ubuntu-docker-lab`. Kết quả trên `mock` chỉ phục vụ phát triển/kiểm thử cục bộ và **không thay thế** Gate `3/3` OS trên **HPE Networking Instant On AP22** thật.

---

## Nguyên tắc cập nhật tài liệu

1. Mọi thay đổi về **phạm vi PoC**, **phương thức AAA trên AP22**, **hợp nhất/triển khai mã nguồn lên `main` (`integration/poc-core`, `feat/poc-scaffold`, `feat/db-schema-and-adapter-contract`, `app/`, `tests/`, `nginx/`, `docker-compose.yml`) hoặc gắn tag `v0.1.0-poc`**, hoặc kích hoạt **Tuần 7–8 (Dự phòng)** phải được **Project Owner (PO)** phê duyệt tại mốc Review #1 / review tuần tương ứng trước khi thực hiện.
2. Không chỉnh sửa các tài liệu nguồn gốc bất biến trên Google Drive `CTIN/` (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`, `Wifi Marketing solution for store_sent.pdf`, các tệp RFC PDF và 16 tệp `.xlsx` trong `README/WMP_SRS_v1.0/`) khi chưa có PO sign-off. Các tài liệu ngữ cảnh sống (`README/PROJECT_CONTEXT.md`), hướng dẫn môi trường và báo cáo tiến độ trên Drive được cập nhật đồng bộ theo trạng thái mới nhất của repository và lab.
3. Không lưu `.env`, mật khẩu thật, API key, token, thông tin định danh cá nhân (PII) hay địa chỉ MAC/IP thật của thiết bị khách vào bất kỳ tài liệu hoặc commit nào trong repository. Toàn bộ ví dụ cấu hình dự án và thiết bị đều sử dụng dữ liệu giả lập.
