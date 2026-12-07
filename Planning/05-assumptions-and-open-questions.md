# Giả định chưa xác minh, Câu hỏi mở & Quản trị rủi ro — CTIN Smart WiFi V1.0

Tài liệu này theo dõi các giả định chưa xác minh từ Slide 12 (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`), thực tế kiểm tra repository hiện tại, cùng các câu hỏi chiến lược cho giai đoạn chuyển tiếp lên MVP (đối chiếu với `Wifi Marketing solution for store_sent.pdf`).

---

## 1. Bảng theo dõi giả định chưa xác minh (Phải chốt trong Tuần 1–2)

| ID | Chủ đề | Giả định / Tình trạng hiện tại | Việc cần xác minh ngay | Chủ trì | Hạn chót | Trạng thái |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| `A-01` | **Tài liệu baseline gốc** | Slide kickoff tổng hợp từ trao đổi dự án; chưa đối chiếu trực tiếp 2 file gốc là **PRD/SRS** và **Product Backlog V1.0**. | Lấy và đối chiếu 2 file gốc để chắc chắn không sót ràng buộc nghiệp vụ hoặc yêu cầu bảo mật mức PoC. | PO | Tuần 1 | Open |
| `A-02` | **Thiết bị & AAA trên Aruba AOS 10** | Chưa rõ model AP, firmware, license thực tế; chưa chắc lab Aruba hỗ trợ **Auth Text** hay bắt buộc dùng **RADIUS**. | Network kiểm kê thiết bị và chạy thử xác minh Auth Text vs RADIUS trên Aruba Central AOS 10 để Dev chốt nhánh Adapter #2. | Network + Dev 1 | Tuần 2 | Open |
| `A-03` | **Mã nguồn `v0.1.0-poc` & Hạ tầng VM** | Trao đổi Sprint 1 nhắc tới mã mẫu cục bộ `v0.1.0-poc`, nhưng **kiểm tra thực tế repository tại commit `257c7d4` hiện mới chỉ có `README.md`, chưa có mã nguồn**. Đồng thời chưa xác minh VM Linux/Docker/PostgreSQL tại CTIN. | Tìm lại mã `v0.1.0-poc` (nếu có ở repo/máy khác) hoặc chốt khởi tạo code mới sạch từ đầu trên VM Linux CTIN. | Dev 1 + PO | Tuần 1 | Open |
| `A-04` | **Nhân sự thực tế & Ngày bắt đầu** | Kế hoạch giả định có 1 PO, 1–2 Dev và 1 Network; đồng hồ 6–8 tuần chỉ chạy khi có quyền lab và 1 nền tảng sẵn sàng. | Chốt danh sách nhân sự cụ thể (1 hay 2 Dev để áp dụng đúng quy tắc tuần tự/song song Slide 8) và ngày kích hoạt Entry Gate. | PO | Tuần 1 | Open |
| `A-05` | **Chứng chỉ TLS lab & Cấu hình Fail-Open** | Hệ điều hành mới (iOS/Android/Windows) thường chặn hoặc cảnh báo nặng Captive Portal nếu dùng self-signed cert không hợp lệ. Ngoài ra AP có thể bật mặc định bypass khi portal unreachable. | Chốt phương án domain + TLS cho Lab VM (internal CA cài trên máy test hoặc cert hợp lệ theo DNS lab) và kiểm tra tắt hoàn toàn Fail-Open trên cả Meraki và Aruba. | Network + Dev 1 | Tuần 2 | Open |

---

## 2. Câu hỏi chiến lược cần dữ liệu PoC để trả lời cho Báo cáo MVP (Tuần 6)

Đối chiếu giữa mục tiêu V1.0 của CTIN và tài liệu tham chiếu thương mại (`Wifi Marketing solution for store_sent.pdf`), Báo cáo cuối PoC gửi PO cần thu thập đủ số liệu thực tế để giải đáp **4 câu hỏi quyết định**:

1. **Bài toán đầu tư phần mềm sau PoC (Build vs Buy vs White-label):**
   - Với mức tham chiếu trên thị trường (thuê SaaS/License khoảng **100.000 VNĐ/AP/tháng** hoặc mua giải pháp White-label), công sức thực tế để tự phát triển và duy trì adapter cho **Meraki + Aruba** (và các hãng kế tiếp như Ruckus, UniFi, MikroTik, TP-Link) là bao nhiêu? Ngưỡng số lượng AP bao nhiêu thì tự xây nền tảng `CTIN Smart WiFi` sẽ hiệu quả hơn thuê license?
2. **Chiến lược triển khai sau `Test Lab` (theo quy trình 5 bước):**
   - Sau khi PoC hoàn tất bước **`Test Lab`**, phạm vi **MVP Pilot (`Test Small size` — 1 điểm triển khai thật với khách thật)** cần chọn những tính năng tối thiểu nào (ví dụ: bổ sung Portal Builder nhẹ, SMS OTP/Zalo OA, Dashboard cơ bản) trước khi mở rộng lên quy mô chuỗi (`Test Regional`)?
3. **Độ chính xác phân tích *Khách mới vs Khách quay lại* trước cơ chế MAC Randomization:**
   - Do iOS và Android mới ngẫu nhiên hóa địa chỉ MAC, việc đo *New vs Return user* chỉ bằng MAC ở bước MVP sẽ bị sai số. Đề xuất phương án định danh chuẩn ở MVP (OTP SĐT, Zalo OA, hoặc cookie/token dài hạn).
4. **Yêu cầu tuân thủ An toàn thông tin & Dữ liệu cá nhân (PII):**
   - Khi MVP chuyển từ ẩn danh (chỉ bấm Đồng ý/Từ chối ở PoC) sang thu thập SĐT, họ tên, ngày sinh, lịch sử ghé thăm, cần thiết kế quy chuẩn bảo vệ dữ liệu cá nhân, phân quyền truy cập, mã hóa và kiểm duyệt nội dung trước khi phát sóng ra điểm triển khai thật như thế nào?

---

## 3. Sổ theo dõi Rủi ro (Risk Register) & Kích hoạt Quỹ dự phòng (Tuần 7–8)

| ID | Rủi ro | Mức độ | Dấu hiệu nhận biết sớm | Biện pháp phòng ngừa / Giảm thiểu | Phương án dự phòng (gắn Tuần 7–8) |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `R-01` | **Chậm bàn giao lab, AP thật hoặc license dashboard** | Cao | Quá giữa Tuần 1 vẫn chưa có tài khoản quản trị lab hoặc chưa có AP thật online. | Áp dụng quy tắc **Entry Gate**: chưa tính đồng hồ tuần PoC nếu chưa có tối thiểu 1 nền tảng sẵn sàng; phát triển trước bằng `Mock Adapter`. | Kích hoạt **Tuần 7–8** sau khi PO duyệt dời mốc lịch tương ứng. |
| `R-02` | **Aruba AOS 10 không chạy được Auth Text, buộc đổi sang RADIUS** | Trung bình - Cao | Kiểm thử Tuần 2 trên Aruba lab báo lỗi Auth Text hoặc thiếu tham số trên AOS 10. | Thiết kế sẵn profile `--profile radius` trong Docker Compose và `Adapter Contract` hỗ trợ cả `HTML_FORM_POST` lẫn `RADIUS_AUTH` ngay từ Tuần 1. | Bật nhánh RADIUS ở Tuần 4; nếu phát sinh cấu hình Accounting phức tạp, dùng **Tuần 7–8** để kiểm thử lại toàn ma trận Aruba. |
| `R-03` | **Lỗi tương thích Captive Network Assistant (CNA) trên iOS / Android / Windows** | Trung bình | Một trong 3 OS không tự bật popup portal, báo lỗi chứng chỉ TLS, hoặc đứt luồng sau khi bấm Đồng ý. | Chuẩn bị chứng chỉ TLS hợp lệ sớm ở Tuần 2; test chéo 3 OS ngay từ Tuần 3 trên nền tảng #1 thay vì chờ tới Tuần 5. | Chỉnh sửa redirect/header hoặc phối hợp nâng cấp firmware AP và chạy lại ma trận bằng chứng trong **Tuần 7–8**. |
| `R-04` | **Trượt phạm vi (Scope Creep) sang tính năng MVP từ tài liệu thương mại** | Trung bình | Phát sinh yêu cầu làm Dashboard Analytics, CMS kéo thả, OTP hoặc SMS ngay trong thời gian 6–8 tuần. | Giữ cứng bảng phân tách In-scope vs Out-of-scope; chỉ chuẩn hóa schema `audit_events` lót đường, không làm UI MVP. | Mọi thay đổi phạm vi phải qua PO phê duyệt chính thức tại mốc review tuần và điều chỉnh tiến độ tương ứng. |
| `R-05` | **Chỉ có 1 Dev phụ trách cả hai hãng và xử lý log** | Trung bình | PO chốt nguồn lực chỉ có 1 Dev ở Tuần 1. | Tuân thủ chặt quy tắc Slide 8: hoàn tất 100% nền tảng #1 và qua Review #2 rồi mới mở nhánh #2; tận dụng script tự động hóa đối chiếu log & redaction. | Cân nhắc kích hoạt 1–2 tuần dự phòng nếu việc tích hợp cả Meraki + Aruba tuần tự vượt quá Tuần 6. |
| `R-06` | **AP bật mặc định Fail-Open hoặc Walled Garden hở sang mạng nội bộ** | Cao (Bảo mật) | Dừng container Portal nhưng khách vẫn vào được Internet, hoặc ping được IP nội bộ. | Bắt buộc đưa `TC-C05` và `TC-C06` vào bài test sớm ngay ở Tuần 3 cho từng hãng thay vì đợi cuối kỳ. | Network rà soát lại ACL/Firewall/Captive profile của AP trước khi cho phép chuyển chặng tiếp theo. |
