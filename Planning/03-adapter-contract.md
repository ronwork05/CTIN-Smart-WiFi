# Hợp đồng tích hợp thiết bị (`Adapter Contract`) — CTIN Smart WiFi V1.0

Tài liệu này quy định giao diện chuẩn hóa giữa **lõi FastAPI Portal** và tầng **Vendor Adapter** (`hpe_instant_on` cho **HPE Networking Instant On Access Point AP22** và `mock` chỉ phục vụ phát triển/kiểm thử cục bộ), bảo đảm phần lõi hoàn toàn độc lập với cơ chế captive portal/AAA riêng của từng dòng thiết bị mạng.

---

## 1. Mục tiêu thiết kế & Nguyên tắc tách rời

1. **Không rẽ nhánh theo hãng trong tầng nghiệp vụ lõi:** Các endpoint của FastAPI (`GET /portal`, `POST /portal/decision`) chỉ làm việc thông qua một giao diện thống nhất (`VendorAdapter`), tuyệt đối không chứa logic `if vendor == "hpe_instant_on" ... elif vendor == "mock" ...`.
2. **Tách bạch hai kiểu thực thi của thiết bị mạng:**
   - **Browser-driven Grant (Chuyển hướng qua trình duyệt):** Portal trả về `HTTP 302 Redirect` (`HTTP_REDIRECT`) hoặc trang HTML tự động submit (`HTML_FORM_POST`) để chính trình duyệt thiết bị khách gửi thông tin cấp quyền tới AP/Gateway.
   - **Backend/AAA-driven Grant (Xác thực qua RADIUS):** Adapter hoặc dịch vụ `FreeRADIUS` đồng hành (`UDP 1812/1813`, `RFC 2865/2866`) kiểm tra trạng thái phiên trong PostgreSQL và trả `Access-Accept` (kèm ghi nhận **RADIUS Accounting `Start`/`Interim-Update`/`Stop`** với `Acct-Session-Id`).
3. **Sẵn sàng mở rộng đa hãng cho giai đoạn sau PoC:** Dựa trên danh mục thiết bị mục tiêu tại `Wifi Marketing solution for store_sent.pdf` (trang 25) và định hướng hợp đồng SDK 12 hàm của `WMP_SRS_v1.0` (`20261208-FL_SRS-ADP-v1.0.xlsx` — `ADP-FR-02`, *Draft for review*), hợp đồng PoC được thiết kế đủ tổng quát để sau PoC có thể cắm thêm adapter cho **Ruckus, Ubiquiti (UniFi), MikroTik, TP-Link, Meganet, Zebra** (cả mô hình controller tập trung lẫn phân tán trên từng AP) và mở rộng dần lên tầng SDK đầy đủ mà không sửa đổi state machine lõi.

---

## 2. Đặc tả giao diện chuẩn (`VendorAdapter`)

Dưới đây là đặc tả kiểu dữ liệu và phương thức tối thiểu mà mọi Adapter trong PoC phải triển khai (minh họa bằng Python `Protocol` và `dataclasses`):

```python
from dataclasses import dataclass, field
from typing import Any, Literal, Mapping, Protocol


ActionType = Literal["HTTP_REDIRECT", "HTML_FORM_POST", "RADIUS_AUTH"]


@dataclass(frozen=True)
class EntryContext:
    """Ngữ cảnh chuẩn hóa được bóc tách từ request ban đầu của AP."""
    vendor: str
    ap_identifier: str               # định danh AP/site/SSID do thiết bị mạng truyền sang
    client_mac: str | None           # MAC thiết bị khách (nếu hãng truyền sang)
    client_ip: str | None            # IP khách trong Guest VLAN (nếu có)
    ssid: str | None
    raw_grant_target: str | None     # đích cấp quyền thô do AP truyền sang (nếu có)
    user_continue_url: str | None    # URL khách định truy cập ban đầu
    vendor_session_ref: str | None   # Tham chiếu phiên từ phía AP (nếu có)
    os_hint: str | None              # Gợi ý UA ban đầu (chỉ phục vụ thống kê/debug)
    extra_params: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidatedGrantTarget:
    """Đích cấp quyền đã vượt qua bước kiểm tra whitelist host/scheme."""
    target_url: str
    allowed_host: str


@dataclass(frozen=True)
class GrantAction:
    """Chỉ thị trả về cho FastAPI để hoàn tất bước cấp quyền."""
    action_type: ActionType
    redirect_url: str | None = None
    form_action_url: str | None = None
    form_fields: Mapping[str, str] = field(default_factory=dict)
    radius_username: str | None = None
    correlation_key: str = ""        # Khóa đối chiếu sang log AP / RADIUS


@dataclass(frozen=True)
class DeclineAction:
    """Chỉ thị trả về khi khách Từ chối (giữ chặn Internet theo chính sách Fail-Closed)."""
    message_code: str
    retry_url: str | None = None


@dataclass(frozen=True)
class AdapterCapabilities:
    """Khai báo năng lực và cơ chế vận hành của Adapter cho Ma trận hỗ trợ."""
    vendor: str
    auth_mechanisms: tuple[str, ...]
    supports_session_expiry_sync: bool
    supports_radius_accounting: bool
    requires_browser_grant_hop: bool
    notes: str = ""


class VendorAdapter(Protocol):
    vendor_code: str

    def capabilities(self) -> AdapterCapabilities:
        """Trả về thông tin cơ chế AAA/Portal được adapter hỗ trợ."""
        ...

    def parse_entry_request(
        self,
        query_params: Mapping[str, str],
        headers: Mapping[str, str],
    ) -> EntryContext:
        """
        Bóc tách tham số đầu vào từ AP thành EntryContext chuẩn.
        Ném AdapterValidationError nếu thiếu trường định danh bắt buộc.
        """
        ...

    def validate_grant_target(
        self,
        entry: EntryContext,
        allowed_grant_hosts: list[str],
    ) -> ValidatedGrantTarget:
        """
        Kiểm tra scheme (https) và hostname của đích cấp quyền với whitelist
        trong deployment_sites nhằm chống Open Redirect & URL Tampering.
        """
        ...

    def build_grant_action(
        self,
        session_token: str,
        entry: EntryContext,
        validated_target: ValidatedGrantTarget,
        site_config: Mapping[str, Any],
    ) -> GrantAction:
        """Sinh chỉ thị cấp quyền sau khi FastAPI xác nhận phiên INIT -> CONSENTED."""
        ...

    def build_decline_action(
        self,
        session_token: str,
        entry: EntryContext,
    ) -> DeclineAction:
        """Sinh phản hồi an toàn khi khách chọn Từ chối."""
        ...

    def extract_reconciliation_keys(
        self,
        entry: EntryContext,
        grant_action: GrantAction | None,
    ) -> dict[str, str]:
        """Trích xuất tập khóa đối chiếu (client_mac, ap_mac, correlation_key) cho audit_events."""
        ...
```

### Quy tắc xử lý lỗi chuẩn (`Fail-Closed`)
- Mọi ngoại lệ từ Adapter (`AdapterValidationError`, `InvalidGrantTargetError`, `AdapterIntegrationError`) đều phải khiến FastAPI:
  1. Ghi bản ghi `ERROR` vào `audit_events` (nếu DB khả dụng) kèm mã lỗi chuẩn hóa, không ghi bí mật.
  2. Trả trang lỗi HTTP an toàn (`400`/`403`/`503`) cho trình duyệt khách và **tuyệt đối không phát sinh hành động chuyển hướng cấp quyền**.

> **Trạng thái hiện thực (cập nhật 15/12/2026):**
> - Hợp đồng `VendorAdapter` 6 phương thức (`app/adapters/{base,errors,validation,registry,hpe_instant_on,mock_adapter}.py`) với 5 dataclass bất biến (`frozen=True`) và `ActionType ∈ {HTTP_REDIRECT, HTML_FORM_POST, RADIUS_AUTH}` đã hợp nhất lên **`main` (`620bee8`, baseline `v0.1.0-poc`)**, pass **`114/114` `pytest`** + **`11/11` Local CA E2E** trên `ubuntu-docker-lab`; nhánh **`feat/ap22-branch-a-adapter-and-radius`** mở rộng hiện thực Nhánh A cho `HpeInstantOnAdapter` và pass **`122/122` `pytest`** cục bộ (chờ E2E `--profile radius` & Review #2 / PO duyệt trước khi merge `main`).
> - Các bài kiểm tra AST (`tests/test_adapters.py` và `tests/test_vendor_adapters.py`) xác nhận không có nhánh `if vendor == ...` hay tên hãng hardcode trong `routers/`, `services/`, `repositories.py`, `state_machine.py`.
> - Hàm `validate_https_grant_target()` đã kiểm chứng chặn `10/10` vector Open Redirect (`http://`, domain lạ, suffix/prefix giả, userinfo `@`, `javascript:`, `//`, `\r\n`, `\`, khoảng trắng đầu, whitelist rỗng -> `403`), kết hợp kiểm tra lặp lại (*defense-in-depth*) trong `PortalService`; mọi nhánh `AdapterError` trên entry & decision đều ghi `ERROR` vào `audit_events` (best-effort, không ghi token/secret).
> - Khả năng mở rộng đa hãng 0 sửa lõi đã được chứng minh qua mô phỏng `UniFiSimAdapter` (`HTML_FORM_POST`) và `MikroTikSimAdapter` (`RADIUS_AUTH`) trong `tests/test_vendor_adapters.py`; đồng thời `002_seed_demo.sql` / `seed.py` chủ đích **không seed** cấu hình `hpe_instant_on` trước khi xác minh lab AP22 (`A-02`, `A-06`).

### Định hướng mở rộng sang Hợp đồng SDK 12 hàm của `WMP_SRS_v1.0` (`FL_SRS-ADP`, MVP)
Trong `WMP_SRS_v1.0` (`20261208-FL_SRS-ADP-v1.0.xlsx` — `ADP-FR-02`, `ADP-BR-04/05`), tầng Adapter của nền tảng thương mại định nghĩa **12 phương thức chuẩn** kèm 4 trạng thái outcome (`Success`, `Failed`, `Unknown`, `Accepted`) và 8 mã lỗi chuẩn (`VALIDATION`, `AUTH_FAILED`, `NOT_SUPPORTED`, `UNREACHABLE`, `RATE_LIMIT`, `TIMEOUT`, `CONFLICT`, `VENDOR_ERROR`). Trong phạm vi PoC 6–8 tuần, `VendorAdapter` giữ gọn **6 phương thức** tập trung vào luồng Captive Portal & đối chiếu log:

| Nhóm năng lực | Phương thức PoC (`VendorAdapter` — 6 hàm) | Ánh xạ mở rộng MVP (`FL_SRS-ADP` `ADP-FR-02` — 12 hàm) | Phạm vi áp dụng |
| :--- | :--- | :--- | :--- |
| **Năng lực & Danh mục** | `capabilities()` | Khai báo `Capability Manifest` (`Supported`/`Unsupported`/`Unknown`) | **PoC + MVP** |
| **Captive Portal Entry & Grant** | `parse_entry_request()`, `validate_grant_target()`, `build_grant_action()`, `build_decline_action()` | `authorizeClient`, `handleEvent` (chuẩn hóa event & kiểm tra nguồn) | **PoC + MVP** |
| **Đối chiếu phiên** | `extract_reconciliation_keys()` | `getSessions` (đối soát phiên & telemetry) | **PoC (rút gọn) -> MVP** |
| **Quản trị vòng đời AP, Provisioning & Policy động** | *Ngoài phạm vi PoC (cấu hình tĩnh trên AP22 lab, tham vấn Cố vấn Network khi cần)* | `validateConnection`, `discoverDevices`, `getDeviceInfo`, `getDeviceStatus`, `provision`, `deprovision`, `disconnectClient`, `applyPolicy`, `getStatistics` | **Chỉ MVP / Sau PoC** |

---

## 3. Đặc tả chi tiết 2 Adapter trong phạm vi PoC

### 3.1. `hpe_instant_on` — HPE Networking Instant On Access Point AP22

* **Phần cứng mục tiêu (`vendor_code = "hpe_instant_on"` — `lab-verified` phần cứng vật lý):** **HPE Networking Instant On Access Point AP22** (Hardware Model `APIN0505`, Ordering SKU `R4W02A` / `AP22-RW` Rest of the World — bản AP lẻ không kèm nguồn DC PSU; UPC `1 90017 44539 7`; `Made in China`), quản lý qua **HPE Instant On Cloud Portal** (chế độ External Captive Portal).
  * **Định danh chuẩn trên tem thân máy (tem đáy & mặt trên khớp nhau — dùng cho Cloud Portal onboarding, whitelist RADIUS NAS & `deployment_sites.ap_identifier`):** S/N **`CNTGKPP0G4`**, Ethernet MAC đã che **`A8:BA:25:XX:XX:XX`** (`AP22_LAB_ETH_MAC_01`), BLE MAC đã che **`F0:1A:A0:XX:XX:XX`** (`AP22_LAB_BLE_MAC_01`), DOM `20250311` (`2025-03-11`), nguồn vào `12V === 1A`, cổng `CONSOLE` *(ánh xạ MAC đầy đủ chỉ giữ trong ghi chú nội bộ/lab riêng, tuyệt đối không lưu MAC thật thô vào repo công khai)*.
  * **Thông số phần cứng tham chiếu (Datasheet):** Dual-radio `802.11ax` `2x2` MIMO (`5GHz` tối đa `1.2 Gbps` / `2.4GHz` tối đa `574 Mbps`, băng thông `20/40/80 MHz`), `1x` cổng uplink `1GbE Base-T` (`PoE 802.3af Class 3`, tối đa `10.1W` PoE / `8.8W` DC `12V`), kích thước `153mm x 153mm x 37mm`, trọng lượng `500g`, `0°C..+40°C`, `~75` client khuyến nghị, tích hợp `TPM`, hỗ trợ `WPA2/WPA3/OWE`.
* **Trạng thái hiện tại trong mã (cập nhật 15/12/2026):**
  * **Trên nhánh `main` (`620bee8`, baseline `v0.1.0-poc`):** `HpeInstantOnAdapter` vẫn giữ dạng **Fail-Closed stub** (`hpe_instant_on_unverified`, HTTP `503`, `auth_mechanisms=()`, vẫn thực thi `validate_https_grant_target()`).
  * **Trên nhánh `feat/ap22-branch-a-adapter-and-radius` *(sau đo redirect `T08` và PO phê duyệt Nhánh A tại `T09`; chưa merge `main`)*:** `HpeInstantOnAdapter` đã triển khai **Nhánh A** (`auth_mechanisms=("HTML_FORM_POST", "RADIUS_AUTH")`): `parse_entry_request()` nhận `cmd=login`, `network`, `site` (`ap_identifier = "<site>::<network>"`), `mac`, `ip`, `apmac` (luôn mask OUI trước khi lưu `extra_params`), `post` (chuẩn hóa `https://<post>/cgi-bin/login`, giữ nguyên input lỗi để trả `403`), `url`; `validate_grant_target()` ép `https` + `allowed_grant_hosts`; `build_grant_action()` trả `HTML_FORM_POST` với `cmd=authenticate`, `user="ctin-" + session_token[:16]`, `password=session_token` đối soát với FreeRADIUS (`status = 'GRANT_INITIATED'` trong cửa sổ `120s`, `Session-Timeout = 900s`). Đang chờ chạy E2E `--profile radius` trên `ubuntu-docker-lab`, kiểm thử thực tế trên AP22 (`3/3` OS) và cổng dừng **Review #2 / PO phê duyệt** trước khi hợp nhất vào `main`.
* **Nguyên tắc xác minh thực nghiệm:** Hợp đồng `VendorAdapter` giữ sẵn cấu trúc cho **2 nhánh tích hợp kỹ thuật**, nhưng nhánh áp dụng chính thức và toàn bộ tên tham số thực tế sẽ được **chốt sau khi xác minh thực tế trên AP22 lab & được Chủ dự án / Reviewer tổng (PO) xác nhận phê duyệt ở Tuần 2 (`lab-verified / Reviewer-approved`) — tuyệt đối không tự suy diễn spec trước khi đo thực nghiệm** (các phần có thể tự kiểm chứng/đề xuất phương án chuẩn được tổng hợp để Chủ dự án tự duyệt và xử lý; chỉ hỏi/nhờ anh Nam xác nhận phần đặc thù hạ tầng mạng không thể tự quyết):

| Tiêu chí | Nhánh A: External Captive Portal + RADIUS (`UDP 1812/1813`, `RFC 2865/2866`) | Nhánh B: External Captive Portal Browser-driven (`HTTP_REDIRECT` / `HTML_FORM_POST`) |
| :--- | :--- | :--- |
| **Điều kiện chọn** | Cấu hình External Captive Portal trên AP22 lab sử dụng hồ sơ **RADIUS** (`UDP 1812` Auth theo `RFC 2865` + `UDP 1813` Accounting `Start`/`Interim-Update`/`Stop` theo `RFC 2866`) để xác thực và ghi nhận phiên khách. | Chỉ áp dụng nếu kiểm chứng thực tế trên lab xác nhận phiên bản firmware AP22 hiện có hỗ trợ cơ chế xác nhận/cấp quyền ngoài qua trình duyệt không cần RADIUS ngoài mà vẫn đáp ứng Fail-Closed & đối chiếu log. |
| **Ánh xạ đầu vào (`parse_entry_request`)** | Chuẩn hóa tham số redirect từ AP22 thành `EntryContext` (`ap_identifier`, `client_mac`, `client_ip`, `ssid`, `raw_grant_target`, `user_continue_url`, `vendor_session_ref`). Bắt buộc resolve `(project_id, site_id)` từ `deployment_sites` phía server (không tin query param dự án từ trình duyệt). | Tương tự Nhánh A ở bước chuẩn hóa `EntryContext` và tra cứu `deployment_sites` phía server; ném `AdapterValidationError` nếu thiếu trường định danh bắt buộc. |
| **Kiểm tra đích cấp quyền (`validate_grant_target`)** | Kiểm tra bắt buộc scheme **`https`** và hostname nằm trong danh sách trắng **`allowed_grant_hosts`** của site (chống Open Redirect & URL Tampering). | Kiểm tra bắt buộc scheme **`https`** và hostname thuộc **`allowed_grant_hosts`** của site; từ chối (`400`/`403`, không redirect) nếu sai lệch. |
| **Hành động cấp quyền (`build_grant_action`)** | Sau khi FastAPI cập nhật nguyên tử `INIT -> CONSENTED` (`WHERE status = 'INIT' AND expires_at > NOW()`), trả về `GrantAction` (`RADIUS_AUTH` hoặc `HTML_FORM_POST`) gửi thông tin phiên/token hợp lệ tới endpoint của AP22 đã whitelist; AP22 truy vấn **FreeRADIUS (`UDP 1812`, `RFC 2865`)** đối chiếu PostgreSQL (`Access-Accept` mở Internet; `Access-Reject` hoặc timeout giữ chặn). | Trả về `GrantAction` (`HTTP_REDIRECT` hoặc `HTML_FORM_POST`) tới đích cấp quyền của AP22 đã qua `validate_grant_target()`, kèm URL đích an toàn sau cấp quyền; giữ nguyên trạng thái chặn nếu trình duyệt không hoàn tất với AP22. |
| **Từ chối & Lỗi (`build_decline_action` / Fail-Closed)** | Khi khách bấm Từ chối (`DECLINED`), hết hạn TTL (`EXPIRED`), replay hoặc lỗi hệ thống/AAA (`ERROR`): trả phản hồi an toàn (`400`/`403`/`503`), **tuyệt đối không phát hành động cấp quyền**. | Khi từ chối, hết hạn hoặc lỗi: giữ nguyên trạng thái chặn trên AP22 (phải tắt hoàn toàn Fail-Open/Bypass trên cấu hình AP22). |
| **Đối chiếu log (`extract_reconciliation_keys`)** | Khớp `session_id`, `client_mac_hash`/`client_mac`, `ap_mac`, `correlation_key`, mốc **UTC (`±5s`)** trên `audit_events` ↔ HPE Instant On Cloud Portal / AP22, cộng thêm **`Acct-Session-Id`** và cặp bản tin **RADIUS Accounting `Start` / `Interim-Update` / `Stop`** trên `UDP 1813` (`RFC 2866`). | Khớp `session_id`, `client_mac_hash`/`client_mac`, `ap_mac`, `correlation_key` và mốc **UTC (`±5s`)** giữa `audit_events` / JSON log FastAPI và nguồn log HPE Instant On Cloud Portal / AP22. |

* **Hạng mục bắt buộc xác minh trên lab AP22 & Chủ dự án / Reviewer tổng (PO) phê duyệt (chỉ tham vấn Hỗ trợ & Cố vấn Network — Anh Nam đối với đặc thù hạ tầng mạng không thể tự quyết; Tuần 1–2 — gắn `A-02`, `A-05`, `A-06` và `TBD-02`, phần Domain/DNS/TLS của `TBD-04` trong `WMP_SRS_v1.0`):**
  * **Đã `lab-verified` (chỉ phần cứng vật lý):** Model `APIN0505`, SKU `R4W02A` (`AP22-RW`, không kèm nguồn DC PSU), định danh thân máy `CNTGKPP0G4` (`AP22_LAB_ETH_MAC_01` / `AP22_LAB_BLE_MAC_01`).
  * **Firmware & Chế độ quản lý:** Đã quan sát trên HPE Instant On Cloud Portal cho thân máy `CNTGKPP0G4`: **firmware runtime `3.4.2.0`**, uplink **`CTIN-HCM-CORE.ctin.vn`**, Guest Portal **`Type: External`**; còn chế độ triển khai (`Private Network Mode` hay `Router Mode`) tiếp tục **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`**.
  * **Cô lập mạng & Walled Garden:** Quy hoạch **Guest SSID / Guest VLAN ID / DHCP / DNS**, rule Firewall cô lập hoàn toàn mạng nội bộ CTIN (chặn DB, SSH VM, IP quản trị AP và cổng RADIUS `1812/1813` từ Guest VLAN; mở `1812/1813` riêng giữa `<ap22-mgmt-ip>` ↔ `<lab-ip>`), cùng danh sách `Allowed Domains` tối thiểu và snapshot Rollback — *hiện `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`*.
  * **Chi tiết giao thức & AAA:** Đã đo `T08` (`15/12/2026`) trên AP22 `3.4.2.0`: bộ query params (`cmd=login`, `mac`, `network`, `ip`, `apmac`, `site`, `post`, `url`), `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]`, và PO duyệt **Nhánh A (`HTML_FORM_POST` + FreeRADIUS `UDP 1812/1813`, `Session-Timeout = 900s`)** tại `T09` (hiện thực trên `feat/ap22-branch-a-adapter-and-radius`). Phần **kiểm chứng sống RADIUS Auth/Acct `Start`/`Stop`, định dạng/múi giờ log xuất trên Cloud Portal, kiểm chứng tắt Fail-Open trên AP22 và Gate `3/3` OS** giữ **`TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)`**.

---

### 3.2. `mock` — Mock Adapter (Chỉ phục vụ phát triển & kiểm thử cục bộ)

* **Mục đích:** Giúp Dev phát triển toàn bộ UI trang chào, state machine PostgreSQL (`INIT -> CONSENTED / DECLINED / EXPIRED / ERROR`), kịch bản 2 dự án mẫu (`proj-demo-a`, `proj-demo-b`), kiểm tra Open Redirect / Fail-Closed và bộ test tự động (`pytest`) ngay trên máy cá nhân / Lab VM sau Review #1 hoặc khi kiểm thử hồi quy cục bộ.
* **Cơ chế:**
  * Nhận tham số giả lập (`ap_id=mock-ap-01`, `client_mac=02:00:00:00:00:01`, `grant_url=https://mock-ap.local/grant`).
  * Cung cấp endpoint giả lập `/mock-ap/grant` ngay trong môi trường dev/test (`ENABLE_MOCK_AP_ENDPOINT`) để giả lập 3 phản hồi (`sim_result=ok|deny|timeout`): cấp quyền thành công (`200 OK`), từ chối (`403 Forbidden`) hoặc timeout (`504 Gateway Timeout`).
  * Đã dựng sẵn và hợp nhất lên `main` (`620bee8`, baseline `v0.1.0-poc` — **`114/114` `pytest`** + **`11/11` Local CA E2E** trên `ubuntu-docker-lab`; **`122/122` `pytest`** trên nhánh `feat/ap22-branch-a-adapter-and-radius`).
* **Cảnh báo bắt buộc (Slide 11):** **`mock` chỉ hỗ trợ phát triển và kiểm thử tự động cục bộ (`dev/test only`) — KHÔNG được tính vào Gate nghiệm thu phần cứng thật (`3/3` OS trên HPE Networking Instant On Access Point AP22).**

---

## 4. Mẫu Ma trận hỗ trợ & Giới hạn từng Adapter (điền kết quả ở Tuần 3–5)

Bảng dưới đây là mẫu chuẩn sẽ được cập nhật đầy đủ trong hồ sơ bàn giao PoC (Slide 6 & 10):

| Nền tảng / Adapter | Chế độ xác thực thực tế | Browser-driven Grant (Redirect / Form POST) | RADIUS Auth (1812) | RADIUS Acct Start/Stop (1813) | Đối chiếu log (UTC ±5s) | iOS / Android / Windows (3/3) | Giới hạn / Lưu ý đặc thù (Firmware, Management Mode, Walled Garden) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **HPE Networking Instant On Access Point AP22** (`hpe_instant_on`) | Nhánh A (`T09` PO Approved; *chờ test sống AP22 + Review #2*) | `HTML_FORM_POST` (`/cgi-bin/login`) | Chuẩn bị FreeRADIUS (`1812`) | Chuẩn bị FreeRADIUS (`1813`, `radacct`) | *`TBD` — Chờ test Tuần 3–5* | *`TBD` — Chờ Gate Tuần 5* | *Phần cứng & `T08` đã `lab-verified`: Model `APIN0505` / SKU `R4W02A` (`AP22-RW`, cần PoE `802.3af` hoặc nguồn `12V` DC rời), thân máy S/N `CNTGKPP0G4`, firmware runtime `3.4.2.0`, uplink `CTIN-HCM-CORE.ctin.vn`, Guest Portal `Type: External`, query params redirect đã đo (`cmd, mac, network, ip, apmac, site, post, url`), `allowed_grant_hosts = ["captive-2022.aio.cloudauth.net"]`, CNA bật trên Android/iOS. Trên `main` (`620bee8`) adapter vẫn giữ stub `503`; trên nhánh `feat/ap22-branch-a-adapter-and-radius` đã hiện thực Nhánh A + FreeRADIUS SQL (`122/122` `pytest`). Toàn bộ `Private Network` vs. `Router Mode`, Guest VLAN ID/DHCP/DNS/ACL, `Allowed Domains`, kiểm chứng tắt Fail-Open, log Cloud Portal, Windows CNA và `3/3` OS E2E giữ `TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)` (`A-02`, `A-05`, `A-06`).* |
| **Mock Adapter** (`mock`) | Giả lập nội bộ (`dev/test only`) | Giả lập (`/mock-ap/grant`) | Không | Không | Tự động nội bộ | N/A (không tính Gate) | *Chỉ dùng phát triển, kiểm thử `pytest` state machine / Open Redirect / Fail-Closed & CI nội bộ (đã pass `114/114` `pytest` + `11/11` Local CA E2E PG 16 + Nginx TLS 443 trên `main` `620bee8`, và `122/122` `pytest` trên `feat/ap22-branch-a-adapter-and-radius`).* |
