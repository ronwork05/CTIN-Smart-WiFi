# Ma trận kiểm thử, Đối chiếu log & Tiêu chí nghiệm thu PoC — CTIN Smart WiFi V1.0

Tài liệu này định nghĩa bộ tiêu chuẩn kiểm chứng thực nghiệm trên lab **HPE Networking Instant On Access Point AP22** dựa trên `CTIN_SmartWiFi_V1_Kickoff_PoC.pptx` (Slide 6, 7, 10 và 11) cùng quy tắc đối chiếu log `UTC ±5s` và ẩn dữ liệu trước khi đóng gói bằng chứng.

---

## 1. Mẫu Inventory Môi trường Lab (Bắt buộc xác minh thực tế & ghi nhận trước khi test)

Mỗi đợt chạy nghiệm thu phải điền đầy đủ bảng thông số môi trường dưới đây (Slide 7 & 10). Các thông số phần cứng/mạng của AP22 được ghi theo **kết quả xác minh thực tế trên lab (`lab-verified`) và phê duyệt của Chủ dự án / Reviewer tổng (PO) (`Reviewer-approved`)**, không tự suy diễn trước; các phần tự kiểm chứng/đề xuất phương án chuẩn được trình Chủ dự án tự duyệt và xử lý, chỉ tham vấn **Anh Nam (Hỗ trợ & Cố vấn Network)** khi gặp vấn đề đặc thù hạ tầng mạng không thể tự quyết:

### 1.1. Thiết bị mạng & Nền tảng điều khiển
> **Trạng thái xác minh hiện tại (cập nhật 15/12/2026):** **Review #1 đã được Chủ dự án / Reviewer tổng (PO) phê duyệt và đóng hoàn toàn (`A-01`, `A-03`, `A-04`)** — nhánh `main` (`620bee8`, giữ tag baseline **`v0.1.0-poc`**) đã hợp nhất `integration/poc-core` + `feat/portal-url-lab-readiness` (**`114/114` `pytest`** + **`11/11` Local CA E2E** trên `ubuntu-docker-lab`) và giữ `HpeInstantOnAdapter` ở dạng **Fail-Closed stub `503`** (`hpe_instant_on_unverified`). Về phần cứng, **HPE Networking Instant On Access Point AP22** (`APIN0505` / SKU `R4W02A` `AP22-RW`, S/N thân máy `CNTGKPP0G4`) đã online trên **HPE Instant On Cloud Portal** với **firmware runtime `3.4.2.0`**, uplink **`CTIN-HCM-CORE.ctin.vn`**, cấu hình Guest Portal **`Type: External`**, đo `T08` đã bắt được bộ query params redirect + bật CNA trên Android/iOS và PO phê duyệt **Nhánh A (`T09`)**; phần hiện thực Nhánh A (`HpeInstantOnAdapter`, FreeRADIUS `UDP 1812/1813`, SQL `003`/`004`, `reconcile_and_redact_logs.py` — **`122/122` `pytest` passed**) đang nằm trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** *(chưa merge `main`)* chờ E2E `--profile radius` và test AP22 thật. Toàn bộ thông số **chế độ quản lý (`Private Network` vs `Router Mode`), mạng/VLAN/DHCP/DNS/Firewall, Domain/IP/ACL thật cho `ubuntu-docker-lab`, Walled Garden (`Allowed Domains`), kiểm chứng sống Auth/Acct RADIUS trên AP22, log Cloud Portal, Fail-Open, Windows CNA (`3/3` OS) và rollback** giữ trạng thái **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** cho tới khi xác minh thực nghiệm và qua các cổng REVIEW.

| Hạng mục | HPE Networking Instant On Access Point AP22 Lab (`hpe_instant_on`) |
| :--- | :--- |
| **Model / SKU phần cứng (`lab-verified`)** | **Product Name:** `HPE Networking Instant On Access Point AP22` \| **Hardware Model:** `APIN0505` \| **Ordering SKU:** `R4W02A` (`AP22-RW` — Rest of the World, bản AP lẻ không kèm nguồn DC PSU; UPC `1 90017 44539 7`; Origin `Made in China`).<br>**Tem trên thân máy (tem mặt đáy & mặt trên khớp nhau — nguồn chuẩn cho Cloud Portal onboarding, whitelist RADIUS NAS & `deployment_sites.ap_identifier`):** S/N **`CNTGKPP0G4`**, Ethernet MAC **`A8:BA:25:XX:XX:XX`** (`AP22_LAB_ETH_MAC_01`), BLE MAC **`F0:1A:A0:XX:XX:XX`** (`AP22_LAB_BLE_MAC_01`), DOM `20250311` (`2025-03-11`), nguồn vào `12V === 1A`, cổng `CONSOLE`. *(Áp dụng quy tắc redaction: che 3 byte cuối trong repo công khai; ánh xạ MAC đầy đủ chỉ lưu trong ghi chú nội bộ/lab riêng).* |
| **Thông số phần cứng tham chiếu (Datasheet)** | Dual-radio `802.11ax` `2x2` MIMO (`5GHz` tối đa `1.2 Gbps` / `2.4GHz` tối đa `574 Mbps`, băng thông `20/40/80 MHz`), `1x` cổng uplink `1GbE Base-T` (`PoE 802.3af Class 3`), công suất tiêu thụ tối đa `10.1W` (PoE) / `8.8W` (DC `12V`), kích thước `153mm x 153mm x 37mm`, trọng lượng `500g`, nhiệt độ hoạt động `0°C` đến `+40°C`, `~75` client khuyến nghị, tích hợp `TPM`, hỗ trợ `WPA2/WPA3/OWE` *(nguồn: `HPE Networking Instant On WiFi 6 Datasheet_ENG.pdf`)*. |
| **Phiên bản Firmware & Uplink (`lab-verified`)** | **`3.4.2.0`** *(quan sát trực tiếp trên **HPE Instant On Cloud Portal** cho thân máy `CNTGKPP0G4`; uplink qua **`CTIN-HCM-CORE.ctin.vn`**; Guest Portal đang đặt **`Type: External`** — `A-02`).* |
| **Chế độ quản lý & Kiến trúc mạng** | **HPE Instant On Cloud Portal** — **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(PO chốt kiến trúc `T07–T08`: AP22 `Private Network Mode` sau uplink `CTIN-HCM-CORE.ctin.vn`; `ubuntu-docker-lab` gắn VirtualBox Adapter 2 `Bridged Adapter` IP tĩnh dải quản trị/lab + DNS nội bộ lab trỏ `<portal-domain>` -> `<lab-ip>` + Local Lab Root CA `lab-root-ca.crt` cài lên 3 OS test — chờ điền giá trị thực tế trên lab — `A-02`, `A-05`)* |
| **Guest SSID / Guest VLAN / DHCP / DNS** | **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(PO chốt triển khai **2 Guest SSID song song** `CTIN-Lab-DemoA` cho `proj-demo-a` và `CTIN-Lab-DemoB` cho `proj-demo-b` gán chung **1 Tagged Guest VLAN riêng** trên switch uplink, DHCP/DNS lab cấp, chưa cần `RFC 8910` Option 114 nếu chưa có sẵn — chờ điền Guest VLAN ID thực tế & xác minh khóa ánh xạ `ap_identifier`/`ssid_name` — `A-05`, `A-06`)* |
| **Firewall / ACL & Walled Garden (`Allowed Domains`)** | **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(PO chốt cô lập **2 lớp**: Guest Network isolation trên Cloud Portal chỉ mở `TCP 443` tới `ubuntu-docker-lab` + Firewall/ACL trên Guest VLAN/Host VM chặn hoàn toàn tới `CTIN-HCM-CORE`, SSH `22`, PostgreSQL `5432`, IP quản trị AP22 & RADIUS `UDP 1812/1813`; `Allowed Domains` khởi đầu tối thiểu chỉ chứa `<portal-domain>` — chờ xác minh thực tế trên lab — `A-05`)* |
| **Cơ chế External Captive Portal & AAA** | **Đã đo `T08` (`15/12/2026`) & PO chốt Nhánh A (`T09`); kiểm chứng sống E2E trên AP22 đang `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(Redirect `3.4.2.0`: `cmd=login`, `mac`, `network`, `ip`, `apmac`, `site`, `post=captive-2022.aio.cloudauth.net`, `url`; grant `HTML_FORM_POST` tới `https://captive-2022.aio.cloudauth.net/cgi-bin/login` + FreeRADIUS `UDP 1812/1813` Auth/Accounting `Start`/`Stop`, `Session-Timeout = 900s` — đã code trên `feat/ap22-branch-a-adapter-and-radius`, chờ chạy `--profile radius` & test sống AP22 `A-02`)* |
| **Cấu hình Fail-Open / Bypass** | **Yêu cầu bắt buộc: Tắt hoàn toàn (Fail-Closed)** — **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(Chờ kiểm chứng thực tế trên cấu hình AP22 lab & `TC-C05`)* |
| **Nguồn xuất log & Đồng bộ thời gian** | **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(Đã sẵn sàng công cụ tự động đối chiếu `UTC ±5s` & redaction 5 bước tại `scripts/reconcile_and_redact_logs.py` trên nhánh `feat/ap22-branch-a-adapter-and-radius` cho PostgreSQL `audit_events` + `radacct` (`Acct-Session-Id`); còn định dạng/múi giờ log xuất từ HPE Instant On Cloud Portal / AP22 chờ thu thập thực tế trên lab — `A-02`)* |
| **File backup cấu hình (Rollback)** | **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`** *(Chụp/ghi snapshot toàn bộ cấu hình AP22 & ACL hiện trạng trước khi chỉnh sửa để phục vụ `TC-E03`)* |

### 1.2. Máy chủ PoC (Lab VM) & Thiết bị đầu cuối kiểm thử
| Thành phần | Phần đã xác minh (`lab-verified` W1) & Phần chờ bổ sung (`TBD`) |
| :--- | :--- |
| **Lab VM (`ubuntu-docker-lab`)** | **Đã xác minh W1 & T03/T06 (`lab-verified` 15/12/2026):** **OS:** `Ubuntu 26.04.1 LTS` (VirtualBox) · **CPU / RAM / Disk:** `4 vCPU` · `3.3 GiB RAM` (`~2.8 GiB` khả dụng) · `48 GB Disk` (`/dev/sda2`, `42 GB` trống) · Python **`3.14.4`** + `~/.venv`, **`pytest 9.2.0`**, Docker Engine **`29.10.1`** (non-root), Docker Compose **`v5.8.1`**, Git **`2.53.0`**. <br>**Đồng hồ hệ thống (`lab-verified` 15/12/2026):** `Time zone: Etc/UTC (+0000)`, `NTP service: active`, `System clock synchronized: yes` *(đã xác nhận sau khi khởi động lại `systemd-timesyncd`; luôn kiểm tra lại `timedatectl status` trước mỗi phiên `TC-D01/D02`)*. |
| **Stack phần mềm (Container)** | **Đã hợp nhất lên `main` (`620bee8`, baseline `v0.1.0-poc`) & pass `11/11` Local CA E2E trên `ubuntu-docker-lab`:** `nginx:1.27-alpine` (TLS 1.2/1.3, `HTTPS 443`, `X-Forwarded-For`, `X-Request-ID`, `proxy_redirect off`, `proxy_intercept_errors on` -> `503` kèm `Cache-Control: no-store` và đầy đủ security headers), FastAPI trong `Dockerfile` (**`python:3.12-slim`**, non-root `appuser`, `TZ=UTC`, healthcheck `/healthz`), **`postgres:16-alpine`** (mạng cô lập `internal_db_net`, không publish port ra host, mount `:ro` `001_schema.sql` & `002_seed_demo.sql`). Trên nhánh **`feat/ap22-branch-a-adapter-and-radius`** *(chờ E2E `--profile radius` & Review #2 / PO duyệt trước khi merge `main`)*, Compose bổ sung `003_radius_accounting.sql`, `004_seed_ap22_lab.sql` và `freeradius` (`--profile radius`, `UDP 1812/1813`).<br>**Lưu ý đồng bộ môi trường & phần `TBD`:** Container chạy Python `3.12-slim` trong khi host `ubuntu-docker-lab` dùng Python `3.14.4` — bài test tái lập `TC-E01` chạy qua Docker Compose để đồng nhất runtime (xem runbook [docs/lab-portal-url-and-ap22-checklist.md](../docs/lab-portal-url-and-ap22-checklist.md), [docs/ap22-t07-t08-execution-runbook.md](../docs/ap22-t07-t08-execution-runbook.md) và [scripts/verify_portal_url.sh](../scripts/verify_portal_url.sh)); thông số **Domain / IP / VLAN / ACL thực tế (`A-05`, `TBD-04`)** đang **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`**. |
| **Thiết bị iOS test (`NFR-14`)** | `TBD` — *Chờ ghi Model máy + phiên bản iOS thật trước khi chạy Gate `TC-A01` trên AP22.* |
| **Thiết bị Android test (`NFR-14`)** | `TBD` — *Chờ ghi Hãng/Model máy + phiên bản Android thật trước khi chạy Gate `TC-A02` trên AP22.* |
| **Thiết bị Windows test (`NFR-14`)** | `TBD` — *Chờ ghi Phiên bản Windows thật + trình duyệt kiểm thử trước khi chạy Gate `TC-A03` trên AP22.* |

---

## 2. Ma trận Kiểm thử chi tiết (Test Matrix)

### Nhóm A — Luồng thành công trên phần cứng thật × 3 hệ điều hành (Gate `3/3` OS trên AP22)
*Yêu cầu bắt buộc: Cả 3 ca `TC-A01` đến `TC-A03` phải đạt **PASS** trên **HPE Networking Instant On Access Point AP22 thật**. (`mock` adapter chỉ phục vụ phát triển & kiểm thử tự động nội bộ, **không tính** vào Gate nghiệm thu phần cứng).*

| Mã TC | Thiết bị thật | Hệ điều hành | Kịch bản kiểm thử | Kết quả kỳ vọng | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-A01` | Instant On AP22 | iOS | Nối SSID khách -> CNA/trình duyệt tự mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu UTC `±5s` khớp | Pending (Chờ xác minh lab AP22, thiết bị thật & Chủ dự án duyệt) | |
| `TC-A02` | Instant On AP22 | Android | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu UTC `±5s` khớp | Pending (Chờ xác minh lab AP22, thiết bị thật & Chủ dự án duyệt) | |
| `TC-A03` | Instant On AP22 | Windows | Nối SSID khách -> mở trang chào -> bấm **Đồng ý** | Thấy trang chào đúng dự án; ra được Internet; log đối chiếu UTC `±5s` khớp | Pending (Chờ xác minh lab AP22, thiết bị thật & Chủ dự án duyệt) | |

### Nhóm B — Multi-project / 2 cấu hình dự án giả lập (trên Instant On AP22 thật)
| Mã TC | Thiết bị | Ngữ cảnh test | Kịch bản kiểm thử | Kết quả kỳ vọng | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-B01` | Instant On AP22 | `proj-demo-a` (`site-a-lab-01`) | Kết nối vào điểm lab/SSID ánh xạ Dự án Demo A | Trang chào hiển thị đúng tiêu đề, nội quy & giao diện Dự án A; DB ghi `project_id=proj-demo-a`, `site_id=site-a-lab-01` | Pending | |
| `TC-B02` | Instant On AP22 | `proj-demo-b` (`site-b-lab-02`) | Kết nối vào điểm lab/SSID ánh xạ Dự án Demo B | Trang chào hiển thị đúng nội dung Dự án B; không lẫn nội dung Dự án A; DB ghi đúng ngữ cảnh `site-b-lab-02` | Pending | |

### Nhóm C — Kiểm soát truy cập, Fail-Closed & Cô lập mạng nội bộ (trên Instant On AP22 thật)
| Mã TC | Tình huống kiểm thử | Thao tác chi tiết | Kết quả kỳ vọng (Bắt buộc Fail-Closed) | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `TC-C01` | **Khách bấm Từ chối** | Mở trang chào -> bấm **Từ chối** -> thử truy cập website ngoài | Thiết bị vẫn bị **chặn Internet**; Portal ghi `DECLINED` + hướng dẫn thử lại, không phát hành động cấp quyền | Pending | |
| `TC-C02` | **Hết hạn phiên đăng nhập Portal** | Mở trang chào -> chờ quá `login_ttl_seconds` -> bấm **Đồng ý** | Portal từ chối, cập nhật nguyên tử không khớp (`INIT` + `expires_at > NOW()`), ghi `EXPIRED`, yêu cầu tải lại phiên mới; khách vẫn bị chặn Internet | Pending | |
| `TC-C03` | **Hết hạn phiên mạng trên AP22** | Khách đã ra được Internet -> chờ hết session timeout trên AP22 | AP22 tự ngắt Internet, đưa khách về pre-auth; mở trình duyệt bị đẩy lại trang chào (và phát RADIUS Accounting `Stop` nếu bật RADIUS) | Pending | |
| `TC-C04` | **Request sai / Tamper URL / Open Redirect / Replay** | Sửa `project_id` hoặc đổi tham số đích cấp quyền (grant URL) sang `http://...` hoặc `https://evil.example`, hoặc replay `session_token` đã dùng | FastAPI từ chối an toàn (`400`/`403`), ghi `ERROR`/`EXPIRED`, tuyệt đối không redirect ra host lạ; Internet tiếp tục bị chặn | Pending | |
| `TC-C05` | **Portal / PostgreSQL / RADIUS lỗi** | Tạm dừng container `fastapi-portal` hoặc `postgres` (hoặc `freeradius`) -> khách mới nối WiFi | Portal trả `503` (nếu còn Nginx/FastAPI) và **không tự lọt ra Internet** (tắt fail-open được chứng minh); sau khi bật lại container hệ thống phục hồi bình thường | Pending | |
| `TC-C06` | **Cô lập mạng nội bộ (trước & sau cấp quyền)** | Từ máy khách Guest VLAN (cả trước và sau khi bấm Đồng ý), ping/curl/kết nối tới IP quản trị AP22, IP nội bộ CTIN, PostgreSQL port, SSH VM, và cổng RADIUS `UDP 1812/1813` | Toàn bộ lưu lượng tới mạng nội bộ, cổng quản trị, DB và RADIUS `1812/1813` đều bị Firewall/Guest VLAN **chặn hoàn toàn** | Pending | |

### Nhóm D — Đối chiếu log (Log Reconciliation)
| Mã TC | Nguồn đối chiếu | Yêu cầu kiểm chứng đối chiếu | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :---: | :--- |
| `TC-D01` | Portal/DB <-> HPE Instant On Cloud Portal / AP22 | Đối chiếu tối thiểu 1 lượt thành công + 1 lượt từ chối/lỗi giữa `audit_events` / log JSON FastAPI và log HPE Instant On Cloud Portal / AP22 khớp `client_mac_hash`/`client_mac`, `ap_mac`, `correlation_key` và mốc thời gian **UTC (`±5 giây`)**. | Pending | |
| `TC-D02` | Portal/DB <-> FreeRADIUS (`UDP 1812/1813`) | *(Nếu bật RADIUS, `RFC 2865/2866`)* Đối chiếu giữa `audit_events` và log FreeRADIUS (`radacct` / log text), bắt buộc chứng minh đủ cặp bản tin **RADIUS Accounting `Start` (lúc mở mạng, kèm `Interim-Update` nếu bật) và `Stop` (lúc hết hạn/ngắt kết nối)** khớp **`Acct-Session-Id`** trong ngưỡng **UTC (`±5 giây`)**. | Pending | |

### Nhóm E — Kiểm thử tự động nội bộ, Tái lập độc lập & Rollback
| Mã TC | Tình huống kiểm thử | Tiêu chuẩn đạt | Trạng thái | Link bằng chứng |
| :--- | :--- | :--- | :---: | :--- |
| `TC-E01` | **Dựng lại độc lập theo `README.md`** | Một thành viên **không phải người viết chính** clone tag PoC lên Ubuntu VM sạch, làm theo đúng `README.md` (`docker compose up/down` với `python:3.12-slim` + **PostgreSQL 16 + Nginx TLS 443**, kiểm tra `timedatectl status` `Etc/UTC` + NTP, nạp seed giả lập `002_seed_demo.sql`, test/demo, dừng lab) thành công không cần hỗ trợ miệng. | Pending | |
| `TC-E02` | **Kiểm thử tự động `pytest` (`mock` & state machine)** | Chạy `pytest` pass 100% các test case state machine (`INIT -> CONSENTED/DECLINED/EXPIRED/ERROR`), chống Open Redirect (`https` + `allowed_grant_hosts`), Fail-Closed (`400/403/503`), AST zero vendor branching, cấu hình `MAC_HASH_SECRET` và `mock` adapter trên cả **PostgreSQL 16 + Nginx TLS 443** sau khi hợp nhất lên `main` *(Ngày `15/12/2026`, nhánh `main` `620bee8` đã pass **`114/114` `pytest`** và **`11/11` bước** `scripts/verify_portal_url.sh --domain portal.lab.local --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt` trên `ubuntu-docker-lab`; tiếp theo nhánh `feat/ap22-branch-a-adapter-and-radius` đã pass **`122/122` `pytest`** cục bộ cho `HpeInstantOnAdapter` Nhánh A, FreeRADIUS configs & `reconcile_and_redact_logs.py`, đang chờ chạy E2E `--profile radius` trên `ubuntu-docker-lab` — chỉ kiểm chứng phần mềm/Local CA, **không thay thế** Gate `TC-A01..A03` trên AP22 thật)*. | PASS (`main` `114/114` + `11/11` Local CA E2E; Branch A `122/122` `pytest` cục bộ, chờ `--profile radius` E2E; không thay thế Gate AP22 `TC-A01..A03`) | |
| `TC-E03` | **Rollback cấu hình lab** | Khôi phục cấu hình AP22/Firewall/Guest VLAN về bản trước PoC theo tài liệu rollback (được Chủ dự án / Reviewer tổng duyệt, có sự hỗ trợ/tư vấn của Cố vấn Network — Anh Nam đối với phần cấu hình thiết bị mạng) trong thời gian kiểm soát. | Pending | |

---

## 3. Quy trình Đối chiếu log & Quy tắc ẩn dữ liệu (Redaction)

### 3.1. Chuẩn đối chiếu log
1. **Đồng bộ đồng hồ:** Trước mỗi phiên test, xác nhận Lab VM chạy **`timedatectl status`** hiển thị `Time zone: Etc/UTC`, `NTP service: active`, `System clock synchronized: yes` và đối chiếu mốc thời gian với HPE Instant On Cloud Portal / AP22 (ghi nhận rõ offset nếu giao diện web hiển thị giờ địa phương GMT+7).
2. **Trích xuất theo `correlation_key` / `session_id`:** Xuất log JSON từ `fastapi-portal` và query từ `audit_events` theo khoảng thời gian lượt test, ghép với log xuất từ **HPE Instant On Cloud Portal / AP22** và **FreeRADIUS** (`radacct` hoặc log text kèm `Acct-Session-Id` nếu bật RADIUS).
3. **Lưu cặp bằng chứng:** Mỗi lượt test trong Nhóm D lưu thành 1 cặp file song song (log Portal + log Thiết bị/AAA) có đánh dấu mốc thời gian khớp nhau trong ngưỡng **`±5 giây`**.

### 3.2. Checklist ẩn dữ liệu (Redaction) trước khi đưa vào Hồ sơ bàn giao
Tuyệt đối thực hiện kiểm tra 5 mục sau trước khi đính kèm log, file cấu hình hoặc ảnh/video trình **Chủ dự án / Reviewer tổng (PO)** review và phê duyệt:
- [ ] Đã xóa/che toàn bộ **API key, RADIUS shared secret, mật khẩu DB, mật khẩu quản trị AP22 / HPE Instant On Cloud Portal**.
- [ ] Đã che hoặc thay bằng giá trị giả lập các **địa chỉ IP public thật** hoặc dải IP nội bộ nhạy cảm của hạ tầng CTIN.
- [ ] Đã che/hash địa chỉ **MAC thật** của cả thiết bị khách dùng test lẫn thiết bị hạ tầng lab (**AP22 Ethernet/BLE MAC**) trong tài liệu/log/repo công khai (chỉ giữ 3 byte OUI kèm mask hoặc mã hóa nhất quán như `A8:BA:25:XX:XX:XX` / `AP22_LAB_ETH_MAC_01`, `F0:1A:A0:XX:XX:XX` / `AP22_LAB_BLE_MAC_01`, `CLIENT_MAC_01` để vẫn đối chiếu được giữa 2 file log; ánh xạ đầy đủ chỉ giữ trong ghi chú nội bộ/lab riêng).
- [ ] Đã kiểm tra ảnh chụp màn hình / video quay demo không để lộ tab trình duyệt cá nhân, thông tin đăng nhập, hoặc số điện thoại/email cá nhân.
- [ ] Không commit bất kỳ file `.env` hay file log thô chưa redaction lên Git repository.

---

## 4. Checklist Ký duyệt Nghiệm thu PoC (Dành cho Chủ dự án / Reviewer tổng (PO) — Slide 10 & 11)

> **Cổng dừng Review #3:** Tại mốc nghiệm thu cuối PoC, agent và nhóm hỗ trợ **bắt buộc dừng và chờ Chủ dự án / Reviewer tổng duy nhất xác nhận kết luận** bên dưới trước khi đóng PoC hoặc thực thi các bước tiếp theo.

| Hạng mục nghiệm thu | Điều kiện đạt chuẩn | Đạt / Chưa đạt | Ghi chú Chủ dự án / Reviewer tổng |
| :--- | :--- | :---: | :--- |
| **1. Gate phần cứng thật — Luồng thành công** | **HPE Networking Instant On Access Point AP22** thật đạt đủ **3/3 OS (iOS, Android, Windows)** mở đúng portal và vào Internet thành công sau khi đồng ý (*`mock` không tính vào Gate*). | [ ] | |
| **2. Kiểm soát truy cập (Fail-Closed & Isolation)** | Từ chối, hết hạn phiên, request sai/tamper/replay, lỗi Portal/DB/RADIUS giữ chặn Internet (`400/403/503`, không redirect); mạng nội bộ CTIN, PostgreSQL và RADIUS `1812/1813` cô lập hoàn toàn khỏi Guest VLAN. | [ ] | |
| **3. Multi-project & Đối chiếu log** | 2 dự án giả lập (`proj-demo-a`, `proj-demo-b`) trả đúng trang chào; mọi ca test chính có bằng chứng đối chiếu log Portal <-> AP22 / RADIUS (`UTC ±5s`, kèm `Acct-Session-Id` nếu dùng RADIUS) đã redaction. | [ ] | |
| **4. Bản chạy tái lập & Hồ sơ bàn giao** | Đủ 4 bộ hồ sơ bàn giao (Bản chạy + tag PoC, Hồ sơ tích hợp AP22, Bộ bằng chứng, Báo cáo cho Chủ dự án gồm Threat Model & Đề xuất MVP); `pytest` & `docker compose up/down` pass; người khác dựng lại & demo thành công theo `README.md`. | [ ] | |
| **Kết luận nghiệm thu PoC** | **[ ] ĐẠT NGHIỆM THU PoC** / **[ ] CẦN BỔ SUNG** | | Chữ ký / Ngày duyệt (Reviewer tổng): |
