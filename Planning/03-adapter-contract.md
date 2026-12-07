# Hợp đồng tích hợp thiết bị (`Adapter Contract`) — CTIN Smart WiFi V1.0

Tài liệu này quy định giao diện chuẩn hóa giữa **lõi FastAPI Portal** và từng **Vendor Adapter** (`meraki`, `aruba`, `mock`), bảo đảm phần lõi hoàn toàn độc lập với cơ chế captive portal/AAA riêng của từng hãng mạng.

---

## 1. Mục tiêu thiết kế & Nguyên tắc tách rời

1. **Không rẽ nhánh theo hãng trong tầng nghiệp vụ lõi:** Các endpoint của FastAPI (`GET /portal`, `POST /portal/decision`) chỉ làm việc thông qua một giao diện thống nhất (`VendorAdapter`), tuyệt đối không chứa logic `if vendor == "meraki" ... elif vendor == "aruba" ...`.
2. **Tách bạch hai kiểu thực thi của thiết bị mạng:**
   - **Browser-driven Grant (Chuyển hướng qua trình duyệt):** Portal trả về `HTTP 302 Redirect` hoặc trang HTML tự động submit (`HTML Form POST`) để chính trình duyệt thiết bị khách gửi thông tin cấp quyền tới AP/Gateway (ví dụ Meraki EXCAP Click-through hoặc Aruba External Captive Portal).
   - **Backend/AAA-driven Grant (Xác thực qua RADIUS):** Adapter hoặc dịch vụ RADIUS đồng hành kiểm tra trạng thái phiên trong PostgreSQL và trả `Access-Accept` (kèm ghi nhận `Accounting Start/Stop`).
3. **Sẵn sàng mở rộng đa hãng cho giai đoạn sau PoC:** Dựa trên danh mục thiết bị mục tiêu tại `Wifi Marketing solution for store_sent.pdf` (trang 25), hợp đồng được thiết kế đủ tổng quát để sau PoC có thể cắm thêm adapter cho **Ruckus, Ubiquiti (UniFi), MikroTik, TP-Link, Meganet, Zebra** (cả mô hình controller tập trung lẫn phân tán trên từng AP) mà không sửa đổi state machine lõi.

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
    ap_identifier: str               # node_mac / apname / essid / site_hint từ AP
    client_mac: str | None           # MAC thiết bị khách (nếu hãng truyền sang)
    client_ip: str | None            # IP khách trong Guest VLAN (nếu có)
    ssid: str | None
    raw_grant_target: str | None     # Đích cấp quyền thô (vd base_grant_url / login_url)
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

---

## 3. Đặc tả chi tiết 3 Adapter trong phạm vi PoC

### 3.1. `meraki` — Cisco Meraki MR (EXCAP Click-through)

* **Cơ chế mục tiêu (Slide 6):** External Captive Portal (EXCAP) chế độ Click-through.
* **Tham số đầu vào dự kiến từ Meraki khi redirect trình duyệt khách:**
  * `base_grant_url`: URL cấp quyền do Meraki truyền sang (phải xác minh scheme `https` và host nằm trong `allowed_grant_hosts` của site, ví dụ domain/IP cục bộ của Meraki AP theo cấu hình lab).
  * `user_continue_url`: URL đích sau khi cấp quyền thành công.
  * `node_mac` / `node_id`: Định danh AP để ánh xạ với `deployment_sites.ap_identifier`.
  * `client_ip`, `client_mac`: Thông tin thiết bị khách phục vụ đối chiếu log.
* **Hành động cấp quyền (`build_grant_action`):**
  * Trả về `GrantAction(action_type="HTTP_REDIRECT", redirect_url=...)` gắn `base_grant_url` đã whitelist cùng `continue_url` an toàn (không để người dùng tự sửa `continue_url` thành URL độc hại; hoặc trỏ về trang "Kết nối thành công" của Portal/site).
  * Trình duyệt khách thực hiện bước chuyển hướng tới Meraki AP; AP thực thi mở cửa Internet cho `client_mac`.
* **Đối chiếu log (`Log Reconciliation`):**
  * Khớp thời điểm UTC (`timestamp_utc`), `ap_mac` (`node_mac`), `client_mac` và sự kiện splash page grant trên Meraki Dashboard.
* **Điểm cần xác minh thực tế trên lab (Tuần 3):** Định dạng chính xác query params theo firmware MR hiện có tại CTIN, xử lý ký tự đặc biệt trong `base_grant_url`, và hành vi của Captive Network Assistant (CNA) trên iOS/Android khi nhận `HTTP 302`.

---

### 3.2. `aruba` — HPE Aruba Central AOS 10 (External Captive Portal)

* **Cơ chế mục tiêu (Slide 6 & 7):** External Captive Portal trên Aruba Central AOS 10. Do chưa xác minh trước cấu hình lab thật, adapter `aruba` phải sẵn sàng cho **2 nhánh kỹ thuật** (sẽ chốt phương án chính sau kiểm thử Tuần 2):

| Tiêu chí | Nhánh A: Auth Text (Portal-to-AP Form/Redirect) | Nhánh B: External Captive Portal + RADIUS |
| :--- | :--- | :--- |
| **Điều kiện chọn** | Aruba AOS 10 lab hỗ trợ đầy đủ External Captive Portal với **Auth Text** không cần RADIUS ngoài. | Cấu hình AOS 10 lab yêu cầu **RADIUS** xác thực phiên khách. |
| **Tham số đầu vào dự kiến** | Các tham số redirect của Aruba (`cmd`, `mac`, `ip`, `essid`, `apname` / `apmac`, `url`, `switchip` / post URL — xác nhận chính xác tên trường trên lab thật). | Tương tự nhánh A ở bước mở trang chào; thêm ánh xạ phiên Portal <-> thông tin xác thực RADIUS. |
| **Cơ chế cấp quyền (`GrantAction`)** | `HTML_FORM_POST` hoặc `HTTP_REDIRECT` để trình duyệt khách gửi thông điệp tới endpoint xác thực của Aruba kèm chuỗi Auth Text đã cấu hình khớp với AP/Central. | `HTML_FORM_POST` gửi token/session đã kích hoạt trong PostgreSQL tới endpoint login của Aruba, hoặc Aruba gọi `FreeRADIUS (UDP 1812)` kiểm tra token hợp lệ trong DB để trả `Access-Accept`. |
| **Kiểm tra phiên & Ngắt phiên** | Aruba AOS 10 quản lý session timeout trực tiếp trên policy AP/Gateway. | Dùng `Session-Timeout` trong RADIUS `Access-Accept` (nếu cấu hình) và thu thập bản tin **RADIUS Accounting `Start` / `Stop`** qua **UDP `1813`**. |
| **Khóa đối chiếu log** | `session_token`, `ap_mac`, `client_mac`, `essid`, timestamp trên Aruba Central / AP log. | Các khóa trên cộng thêm `Acct-Session-Id` và cặp log **Accounting Start / Stop** trên FreeRADIUS. |

---

### 3.3. `mock` — Mock Adapter (Phục vụ phát triển & kiểm thử tự động)

* **Mục đích:** Giúp Dev phát triển toàn bộ UI trang chào, state machine PostgreSQL, kịch bản 2 dự án mẫu và bộ test tự động (`pytest`) ngay trên máy cá nhân / Lab VM trong Tuần 1–2 trước khi cắm AP thật.
* **Cơ chế:**
  * Nhận tham số giả lập (`ap_id=mock-ap-01`, `client_mac=02:00:00:00:00:01`, `grant_url=https://mock-ap.local/grant`).
  * Cung cấp endpoint giả lập `/mock-ap/grant` ngay trong môi trường dev/test để giả lập 3 phản hồi: cấp quyền thành công (`200 OK`), từ chối (`403 Forbidden`) hoặc timeout (`504 Gateway Timeout`).
* **Cảnh báo bắt buộc (Slide 11):** **`mock` chỉ hỗ trợ phát triển và kiểm thử hồi quy phần mềm — KHÔNG được tính vào kết quả Gate đa hãng và tiêu chí nghiệm thu trên thiết bị thật.**

---

## 4. Mẫu Ma trận hỗ trợ & Giới hạn từng Adapter (điền kết quả ở Tuần 3–5)

Bảng dưới đây là mẫu chuẩn sẽ được cập nhật đầy đủ trong hồ sơ bàn giao PoC (Slide 6 & 10):

| Nền tảng / Adapter | Chế độ xác thực thực tế | Auth Text | RADIUS Auth (1812) | RADIUS Acct Start/Stop (1813) | Đối chiếu log Portal <-> AP | iOS / Android / Windows (3/3) | Giới hạn / Lưu ý đặc thù hãng |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Cisco Meraki MR** (`meraki`) | *Chờ xác minh lab (dự kiến EXCAP Click-through)* | N/A | *Chưa dùng trong PoC* | *Chưa dùng trong PoC* | *Chờ test Tuần 3* | *Chờ test Tuần 5* | *Ghi firmware, behavior CNA, walled garden host cần mở* |
| **HPE Aruba Central AOS 10** (`aruba`) | *Chờ xác minh Tuần 2 (Auth Text vs RADIUS)* | *Chờ test* | *Chờ test* | *Chờ test* | *Chờ test Tuần 4* | *Chờ test Tuần 5* | *Ghi model/license, yêu cầu TLS/RADIUS/Accounting thực tế* |
| **Mock Adapter** (`mock`) | Giả lập nội bộ (`dev/test only`) | Giả lập | Không | Không | Tự động nội bộ | N/A (không tính Gate) | *Chỉ dùng phát triển & CI nội bộ* |
