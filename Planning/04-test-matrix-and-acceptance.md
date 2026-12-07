# Ma trận kiểm thử, Đối chiếu log & Tiêu chí nghiệm thu PoC — CTIN Smart WiFi V1.0

Tài liệu này định nghĩa bộ tiêu chuẩn kiểm chứng thực nghiệm trên lab dựa trên Slide 6, 7, 10 và 11 (`CTIN_SmartWiFi_V1_Kickoff_PoC.pptx`) cùng quy tắc ẩn dữ liệu trước khi đóng gói bằng chứng.

---

## 1. Mẫu Inventory Môi trường Lab (Bắt buộc ghi nhận trước khi test)

Mỗi đợt chạy nghiệm thu phải điền đầy đủ bảng thông số môi trường dưới đây (Slide 7 & 10):

### 1.1. Thiết bị mạng & Nền tảng điều khiển
| Hạng mục | Cisco Meraki MR Lab | HPE Aruba Central AOS 10 Lab |
| :--- | :--- | :--- |
| **Model AP** | *(Điền ở Tuần 1–2)* | *(Điền ở Tuần 1–2)* |
| **Firmware / OS thiết bị** | *(Điền ở Tuần 1–2)* | *(Điền ở Tuần 1–2)* |
| **Chế độ quản lý & License** | Meraki Cloud Dashboard *(ghi loại license)* | Aruba Central AOS 10 *(ghi loại license)* |
| **Guest SSID / Guest VLAN** | *(Tên SSID giả lập / VLAN ID lab)* | *(Tên SSID giả lập / VLAN ID lab)* |
| **Cơ chế Portal / AAA** | EXCAP Click-through | External Captive Portal *(Auth Text / RADIUS)* |
| **Cấu hình Fail-Open / Bypass** | **Đã tắt (Fail-Closed)** | **Đã tắt (Fail-Closed)** |
| **File backup cấu hình (Rollback)** | *(Đường dẫn bản lưu đã ẩn bí mật)* | *(Đường dẫn bản lưu đã ẩn bí mật)* |

### 1.2. Máy chủ PoC (Lab VM) & Thiết bị đầu cuối kiểm thử
| Thành phần | Thông số cần ghi nhận thực tế |
| :--- | :--- |
| **Lab VM** | OS Linux distro/version, CPU/RAM/Disk, Docker & Docker Compose version, đồng bộ NTP/UTC |
| **Stack phần mềm** | Nginx version + cấu hình TLS (CA/Domain), FastAPI + Python version, PostgreSQL version, FreeRADIUS (nếu bật) |
| **Thiết bị iOS test** | Model máy + phiên bản iOS *(ví dụ iOS 17/18)* |
| **Thiết bị Android test** | Hãng/Model máy + phiên bản Android *(ví dụ Android 14/15)* |
| **Thiết bị Windows test** | Phiên bản Windows *(ví dụ Windows 11)* + trình duyệt kiểm thử |

---

## 2. Ma trận Kiểm thử chi tiết (Test Matrix)

### Nhóm A — Luồng thành công đa hãng & đa hệ điều hành (Gate đa hãng 3/3 OS × 2 hãng)
*Yêu cầu bắt buộc: Cả 6 ca `TC-A01` đến `TC-A06` phải đạt **PASS** trên **thiết bị thật**.*

| Mã TC | Hãng thật | Hệ điều hành | Kịch bản kiểm thử | Kết quả kỳ vọng | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-A01` | Meraki MR | iOS | Nối SSID khách -> CNA/trình duyệt tự mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |
| `TC-A02` | Meraki MR | Android | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |
| `TC-A03` | Meraki MR | Windows | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |
| `TC-A04` | Aruba AOS 10 | iOS | Nối SSID khách -> CNA/trình duyệt mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |
| `TC-A05` | Aruba AOS 10 | Android | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |
| `TC-A06` | Aruba AOS 10 | Windows | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu khớp | Pending | |

### Nhóm B — Multi-project / 2 cấu hình dự án giả lập
| Mã TC | Hãng | Ngữ cảnh test | Kịch bản kiểm thử | Kết quả kỳ vọng | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-B01` | Meraki MR | `proj-demo-a` (`site-a-lab-01`) | Kết nối vào AP/SSID ánh xạ Dự án Demo A | Trang chào hiển thị đúng tiêu đề, nội quy & giao diện Dự án A; DB ghi `project_id=proj-demo-a` | Pending | |
| `TC-B02` | Meraki MR | `proj-demo-b` (`site-b-lab-02`) | Kết nối vào AP/SSID ánh xạ Dự án Demo B | Trang chào hiển thị đúng nội dung Dự án B; không lẫn nội dung Dự án A | Pending | |
| `TC-B03` | Aruba AOS 10 | `proj-demo-a` (`site-a-lab-01`) | Kết nối vào điểm lab ánh xạ Dự án Demo A | Trang chào hiển thị đúng Dự án A; DB ghi đúng ngữ cảnh `site-a-lab-01` | Pending | |
| `TC-B04` | Aruba AOS 10 | `proj-demo-b` (`site-b-lab-02`) | Kết nối vào điểm lab ánh xạ Dự án Demo B | Trang chào hiển thị đúng Dự án B; không lẫn nội dung Dự án A | Pending | |

### Nhóm C — Kiểm soát truy cập, Fail-Closed & Cô lập mạng nội bộ (Chạy trên cả 2 hãng)
| Mã TC | Tình huống kiểm thử | Thao tác chi tiết | Kết quả kỳ vọng (Bắt buộc Fail-Closed) | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-C01` | **Khách bấm Từ chối** | Mở trang chào -> bấm **Từ chối** -> thử truy cập website ngoài | Thiết bị vẫn bị **chặn Internet**; Portal ghi `DECLINED` + hướng dẫn thử lại | Pending | |
| `TC-C02` | **Hết hạn phiên đăng nhập Portal** | Mở trang chào -> chờ quá `login_ttl_seconds` -> bấm **Đồng ý** | Portal từ chối, ghi `EXPIRED`, yêu cầu tải lại phiên mới; khách vẫn bị chặn Internet | Pending | |
| `TC-C03` | **Hết hạn phiên mạng trên AP** | Khách đã ra được Internet -> chờ hết session timeout của AP | AP/Gateway tự ngắt Internet, đưa khách về pre-auth; mở trình duyệt bị đẩy lại trang chào | Pending | |
| `TC-C04` | **Request sai / Tamper URL / Open Redirect / Replay** | Sửa `project_id` hoặc đổi `base_grant_url` sang `https://evil.example`, hoặc replay `session_token` đã dùng | FastAPI từ chối (`ERROR`), không redirect ra host lạ; Internet tiếp tục bị chặn | Pending | |
| `TC-C05` | **Portal / PostgreSQL / RADIUS lỗi** | Tạm dừng container `fastapi-portal` hoặc `postgres` (hoặc `freeradius`) -> khách mới nối WiFi | Khách mới **không tự lọt ra Internet** (tắt fail-open được chứng minh); sau khi bật lại container hệ thống phục hồi bình thường | Pending | |
| `TC-C06` | **Cô lập mạng nội bộ (trước & sau cấp quyền)** | Từ máy khách (cả trước và sau khi bấm Đồng ý), ping/curl tới IP quản trị AP, IP nội bộ CTIN, DB port, SSH VM | Toàn bộ lưu lượng tới mạng nội bộ & cổng quản trị đều bị Firewall/VLAN **chặn hoàn toàn** | Pending | |

### Nhóm D — Đối chiếu log (Log Reconciliation)
| Mã TC | Hãng | Yêu cầu kiểm chứng đối chiếu | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :---: | :--- |
| `TC-D01` | Meraki MR | Đối chiếu tối thiểu 1 lượt thành công + 1 lượt từ chối/lỗi giữa `audit_events` (PostgreSQL) và Meraki Dashboard Event Log khớp `client_mac`, `ap_mac` và mốc thời gian UTC (±5 giây). | Pending | |
| `TC-D02` | Aruba AOS 10 | Đối chiếu giữa `audit_events` và log Aruba Central / AP. Nếu dùng RADIUS: bắt buộc chứng minh đủ cặp gói tin **RADIUS Accounting `Start` (lúc mở mạng) và `Stop` (lúc hết hạn/ngắt kết nối)** kèm `Acct-Session-Id`. | Pending | |

### Nhóm E — Tái lập độc lập & Rollback
| Mã TC | Tình huống kiểm thử | Tiêu chuẩn đạt | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :---: | :--- |
| `TC-E01` | **Dựng lại độc lập theo `README.md`** | Một thành viên **không phải người viết chính** clone tag PoC lên VM sạch, làm theo đúng `README.md` (dựng, nạp seed giả lập, test/demo, dừng lab) thành công không cần hỗ trợ miệng. | Pending | |
| `TC-E02` | **Rollback cấu hình lab** | Khôi phục cấu hình AP/Firewall về bản trước PoC theo tài liệu rollback của Network trong thời gian kiểm soát. | Pending | |

---

## 3. Quy trình Đối chiếu log & Quy tắc ẩn dữ liệu (Redaction)

### 3.1. Chuẩn đối chiếu log
1. **Đồng bộ đồng hồ:** Trước mỗi phiên test, xác nhận cả Lab VM (`timedatectl status`) và thiết bị mạng đều đồng bộ NTP theo **UTC** (hoặc ghi nhận rõ offset nếu Dashboard hiển thị giờ địa phương GMT+7).
2. **Trích xuất theo `correlation_key` / `session_id`:** Xuất log JSON từ `fastapi-portal` và query từ `audit_events` theo khoảng thời gian lượt test, ghép với log xuất từ Meraki Dashboard / Aruba Central / FreeRADIUS (`radacct` hoặc log text).
3. **Lưu cặp bằng chứng:** Mỗi lượt test trong Nhóm D lưu thành 1 cặp file song song (log Portal + log Thiết bị/AAA) có đánh dấu mốc thời gian khớp nhau.

### 3.2. Checklist ẩn dữ liệu (Redaction) trước khi đưa vào Hồ sơ bàn giao
Tuyệt đối thực hiện kiểm tra 5 mục sau trước khi đính kèm log, file cấu hình hoặc ảnh/video cho PO:
- [ ] Đã xóa/che toàn bộ **API key, RADIUS shared secret, mật khẩu DB, mật khẩu quản trị AP/Central**.
- [ ] Đã che hoặc thay bằng giá trị giả lập các **địa chỉ IP public thật** hoặc dải IP nội bộ nhạy cảm của hạ tầng CTIN.
- [ ] Đã che/hash địa chỉ **MAC thật** của thiết bị cá nhân dùng test (chỉ giữ 3 byte OUI hoặc mã hóa nhất quán như `CLIENT_MAC_01` để vẫn đối chiếu được giữa 2 file log).
- [ ] Đã kiểm tra ảnh chụp màn hình / video quay demo không để lộ tab trình duyệt cá nhân, thông tin đăng nhập, hoặc số điện thoại/email cá nhân.
- [ ] Không commit bất kỳ file `.env` hay file log thô chưa redaction lên Git repository.

---

## 4. Checklist Ký duyệt Nghiệm thu PoC (Dành cho PO — Slide 10 & 11)

| Hạng mục nghiệm thu | Điều kiện đạt chuẩn | Đạt / Chưa đạt | Ghi chú PO |
| :--- | :--- | :---: | :--- |
| **1. Gate đa hãng — Luồng thành công** | Meraki MR (3/3 OS: iOS, Android, Windows) **VÀ** Aruba AOS 10 (3/3 OS: iOS, Android, Windows) đều mở portal và vào Internet thành công. | [ ] | |
| **2. Kiểm soát truy cập (Fail-Closed & Isolation)** | Từ chối, hết hạn phiên, request sai, lỗi Portal/DB/AAA giữ chặn Internet; mạng nội bộ cô lập hoàn toàn trên cả 2 hãng. | [ ] | |
| **3. Multi-project & Đối chiếu log** | 2 dự án giả lập trả đúng trang chào; mọi ca test chính có bằng chứng đối chiếu log Portal <-> Thiết bị/AAA đã redaction. | [ ] | |
| **4. Bản chạy tái lập & Hồ sơ bàn giao** | Đủ 4 bộ hồ sơ bàn giao (Bản chạy + tag PoC, Hồ sơ tích hợp, Bộ bằng chứng, Báo cáo PO gồm Threat Model & Đề xuất MVP); người khác dựng lại & demo thành công theo `README.md`. | [ ] | |
| **Kết luận nghiệm thu PoC** | **[ ] ĐẠT NGHIỆM THU PoC** / **[ ] CẦN BỔ SUNG** | | Chữ ký / Ngày duyệt: |
