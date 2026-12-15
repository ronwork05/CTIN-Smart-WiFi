# Runbook Thực Thi T07–T08: Cấu Hình AP22 (`CNTGKPP0G4`), Mạng VirtualBox & Phiếu Đo Redirect

Tài liệu này hướng dẫn từng bước thao tác thực tế khi nhận được thông số hạ tầng lab (`<lab-ip>`, `<guest-vlan-id>`, DNS/NAT, ACL) từ **Anh Nam (Cố vấn Network)**: đấu nối mạng `ubuntu-docker-lab`, cài chứng chỉ TLS cho máy test, cấu hình **HPE Instant On Cloud Portal (`T07`)**, bắt tham số redirect thật & kiểm chứng sớm Fail-Closed (`T08`), và tổng hợp dữ liệu vào cổng chốt PO (`T09`) trước khi lập trình `HpeInstantOnAdapter` (`T10`).

> **Nguyên tắc an toàn & chống suy diễn:**
> - **Không bịa** bất kỳ IP nội bộ, VLAN ID, FQDN, query parameter, API key hay RADIUS secret nào. Mọi giá trị chưa xác minh giữ nguyên placeholder (`<portal-domain>`, `<lab-ip>`, `<guest-vlan-id>`, `<guest-vlan-cidr>`, `<ap22-mgmt-ip>`) hoặc `TBD / Pending Lab`.
> - Trong suốt quá trình đo `T07–T08` trên `main` (`620bee8`), `HpeInstantOnAdapter` giữ nguyên **Fail-Closed stub `503`** (`hpe_instant_on_unverified`), bảo đảm AP22 không cấp quyền nhầm trong lúc đo redirect. Sau khi đã bắt xong `T08` và PO duyệt Nhánh A tại `T09`, triển khai chạy trên nhánh `feat/ap22-branch-a-adapter-and-radius` với `docker compose --profile radius up -d --build` (nếu dùng lại volume `postgres_data` cũ, chạy `docker compose down -v` trước `up` hoặc nạp thủ công `003_radius_accounting.sql` và `004_seed_ap22_lab.sql`) và kiểm chứng tự động bằng `./scripts/verify_branch_a_radius.sh --domain <portal-domain> --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt`.
> - Tuyệt đối **không commit** `.env`, `nginx/certs/*.crt|*.key`, bản chụp chứa thông tin đăng nhập, PII hoặc địa chỉ MAC thật thô lên Git.

---

## Phần 1 — Hạ tầng mạng VirtualBox (`ubuntu-docker-lab`), UFW & Chứng chỉ TLS cho thiết bị test

### 1.1. Cấu hình mạng VirtualBox cho `ubuntu-docker-lab`
- **Phương án chính (PO đã chốt `15/12/2026`): VirtualBox Adapter 2 `Bridged Adapter` (IP tĩnh dải quản trị/lab, tách hẳn Guest VLAN)**
  1. Tắt VM (`docker compose down` -> `sudo poweroff`), mở *VirtualBox Settings -> Network -> Adapter 2*: bật **Enable Network Adapter**, chọn `Attached to: Bridged Adapter` gắn vào card mạng đang nối mạng lab CTIN (giữ nguyên Adapter 1 `NAT` để giữ SSH `2222` từ máy Windows).
  2. Khởi động lại VM, cấu hình IP tĩnh `<lab-ip>/<prefix>` (cùng dải mạng quản trị/lab với uplink AP22, tách hẳn Guest VLAN) qua `netplan` mẫu (thay đúng `<bridged-nic>`, `<lab-ip>/<prefix>`, `<gateway-ip>`, `<dns-ip>` được cấp):
     ```yaml
     # /etc/netplan/60-lab-bridged.yaml (sudo chmod 600 && sudo netplan apply)
     network:
       version: 2
       ethernets:
         <bridged-nic>:
           addresses: [<lab-ip>/<prefix>]
           routes:
             - to: default
               via: <gateway-ip>
           nameservers:
             addresses: [<dns-ip>]
     ```
  3. Bật và cấu hình tường lửa `ufw` trên `ubuntu-docker-lab` theo nguyên tắc tối thiểu:
     ```bash
     # Chỉ mở HTTPS 443 cho Portal URL (giữ SSH trên Adapter 1 NAT, chặn từ Guest VLAN)
     sudo ufw allow in on <bridged-nic> proto tcp to <lab-ip> port 443
     sudo ufw deny in from <guest-vlan-cidr> to any port 22
     sudo ufw deny in from <guest-vlan-cidr> to any port 5432

     # Chặn mặc định RADIUS UDP 1812/1813 từ Guest VLAN; chỉ mở giữa AP22 <-> Lab VM
     sudo ufw deny in from <guest-vlan-cidr> to any port 1812 proto udp
     sudo ufw deny in from <guest-vlan-cidr> to any port 1813 proto udp
     sudo ufw allow from <ap22-mgmt-ip> to <lab-ip> port 1812,1813 proto udp
     ```
  4. **Pre-flight check mạng & DNS trước khi cấu hình Cloud Portal:**
     ```bash
     ip -4 addr show <bridged-nic>
     dig +short <portal-domain> @<dns-ip>
     curl --cacert nginx/certs/lab-ca/lab-root-ca.crt https://<portal-domain>/healthz
     ```

- *(Dự phòng nếu switch lab khóa port-security/không cấp thêm MAC cho Bridged: giữ VirtualBox `NAT` + Port Forwarding `TCP 443 -> 443` và `UDP 1812/1813` chỉ từ `<ap22-mgmt-ip>` qua Windows Host Firewall).*

### 1.2. Chuẩn bị đồng hồ UTC & chứng chỉ TLS tin cậy trên 3 thiết bị test (`iOS` / `Android` / `Windows`)
1. **Kiểm tra đồng hồ UTC trên `ubuntu-docker-lab` trước mọi phiên test:**
   ```bash
   timedatectl status
   # Bắt buộc đạt: Time zone: Etc/UTC, NTP service: active, System clock synchronized: yes
   ```
2. **Chuẩn bị chứng chỉ TLS theo phương án PO chốt (`15/12/2026` — DNS nội bộ lab + Local Lab Root CA, không cần public domain):**
   - **Luồng chính:** Anh Nam / lab DNS tạo 1 bản ghi `A` nội bộ (`<portal-domain>`, ví dụ `portal.lab.local`) -> `<lab-ip>`, kết hợp sinh cert fullchain trên `ubuntu-docker-lab`:
     1. Chạy `./scripts/gen_lab_local_ca.sh <portal-domain> --ip <lab-ip> --force` trên `ubuntu-docker-lab`.
     2. Chạy kiểm chứng trước: `./scripts/verify_portal_url.sh --domain <portal-domain> --ip 127.0.0.1 --cacert nginx/certs/lab-ca/lab-root-ca.crt`.
     3. **Chỉ phân phối file công khai `nginx/certs/lab-ca/lab-root-ca.crt`** (tuyệt đối **không** copy `lab-root-ca.key` hay `portal.key`) để cài đặt tin cậy lên 3 máy test:
        - **iOS:** Gửi/tải `lab-root-ca.crt` -> *Settings -> Profile Downloaded -> Install* -> vào *Settings -> General -> About -> Certificate Trust Settings* -> bật **Enable Full Trust for Root Certificates**.
        - **Android:** *Settings -> Security & privacy -> Encryption & credentials -> Install a certificate -> CA certificate* -> chọn `lab-root-ca.crt`.
        - **Windows:** Mở `lab-root-ca.crt` -> *Install Certificate -> Local Machine -> Trusted Root Certification Authorities*.
   - *(Nâng cấp tùy chọn sau này nếu có public test domain + Let's Encrypt DNS-01: thay `nginx/certs/portal.crt` & `portal.key` bằng fullchain Let's Encrypt, khi đó không cần cài Root CA lên thiết bị test).*

---

## Phần 2 — Checklist thao tác trên HPE Instant On Cloud Portal (`T07`)

Áp dụng cho phần cứng thật **HPE Networking Instant On AP22** (`S/N: CNTGKPP0G4`, `SKU: R4W02A`, `Model: APIN0505`, firmware runtime **`3.4.2.0`**, uplink **`CTIN-HCM-CORE.ctin.vn`**).

- [ ] **Bước 0 — Bắt buộc chụp Snapshot phục vụ Rollback (`TC-E03`):**
  Trước khi bấm lưu bất kỳ thay đổi nào, chụp ảnh màn hình / xuất ghi chú toàn bộ cấu hình hiện trạng trên Cloud Portal (Management Mode, các SSID đang phát, cấu hình VLAN, ACL/Allowed Domains hiện có). Lưu vào thư mục nội bộ ngoài Git và che toàn bộ secret/MAC thật theo quy tắc redaction.
- [ ] **Bước 1 — Xác nhận Chế độ quản lý (`Management Mode`):**
  Kiểm tra AP22 `CNTGKPP0G4` đang vận hành ở **`Private Network Mode`** (sau uplink `CTIN-HCM-CORE.ctin.vn`); ghi nhận lại vào Phiếu Phần 4.
- [ ] **Bước 2 — Tạo 2 Guest SSID song song trên chung 1 Tagged Guest VLAN (`<guest-vlan-id>`):**
  - Tạo Guest SSID 1: **`CTIN-Lab-DemoA`** (dành cho `proj-demo-a` / `site-a-lab-01`), gán Tagged VLAN **`<guest-vlan-id>`** (trên switch uplink tới AP22, DHCP/DNS lab cấp).
  - Tạo Guest SSID 2: **`CTIN-Lab-DemoB`** (dành cho `proj-demo-b` / `site-b-lab-02`), gán Tagged VLAN **`<guest-vlan-id>`**.
  - Bảo đảm máy khách nối vào 2 SSID nhận đúng IP/DHCP và DNS từ Guest VLAN, có thể phân giải `<portal-domain>` -> `<lab-ip>`.
- [ ] **Bước 3 — Bật cô lập mạng, Walled Garden (`Allowed Domains`) & Tắt Fail-Open:**
  - Bật tính năng cô lập Guest Network trên Cloud Portal: chặn toàn bộ mạng nội bộ CTIN, chỉ cho phép truy cập `<lab-ip>` cổng `TCP 443` (kết hợp ACL tầng switch/firewall từ Anh Nam — `TC-C06`).
  - Mục **`Allowed Domains`** (Walled Garden): khởi đầu **chỉ điền `<portal-domain>`** (chỉ bổ sung domain tối thiểu nếu đo CNA trên 3 OS thực sự yêu cầu).
  - Kiểm tra và xác nhận **tắt hoàn toàn mọi tùy chọn Fail-Open / Bypass** (giữ chặn Internet khi Portal/RADIUS không khả dụng — `TC-C05`).
- [ ] **Bước 4 — Cấu hình External Captive Portal (`Portal URL`):**
  - Trên cấu hình Guest Portal của cả `CTIN-Lab-DemoA` và `CTIN-Lab-DemoB`: chọn **`Type: External`**.
  - Điền **`Portal URL`**: `https://<portal-domain>/portal/hpe_instant_on`
    *(Ghi chú: Trong bước đo `T08`, endpoint `/portal/hpe_instant_on` cố ý trả **Fail-Closed `503`** `hpe_instant_on_unverified` — đủ để ghi nhận chính xác URL redirect & query params từ AP22 mà vẫn giữ chặn Internet an toàn).*
- [ ] **Bước 5 — (Nếu kiểm chứng Nhánh A RADIUS) Ghi chú hồ sơ RADIUS:**
  - Chỉ nhập thông số RADIUS server (`<lab-ip>`, Auth `UDP 1812`, Accounting `UDP 1813`, `Session-Timeout` `15 phút`, shared secret sinh mới bằng `openssl rand -hex 24` khớp 100% `.env`) khi hạ tầng xác nhận mở được `UDP 1812/1813` giữa AP22 ↔ `ubuntu-docker-lab` và đã cô lập khỏi `<guest-vlan-cidr>`.
  - Trên `.env` đặt `RADIUS_BIND_IP=<lab-ip>` và `RADIUS_CLIENT_CIDR=<ap22-mgmt-ip>/32` (ít quyền nhất, kết hợp IP tĩnh/DHCP Reservation cho AP22); giữ **`Require RADIUS Message-Authenticator = ON`** trên Cloud Portal (đồng bộ với `require_message_authenticator = yes` cho `client ap22_lab` trong `freeradius/raddb/clients.conf.tmpl`).

---

## Phần 3 — Quy trình bắt tham số redirect & kiểm chứng sớm Fail-Closed (`T08`)

1. **Dựng stack trên `ubuntu-docker-lab` & theo dõi log trực tiếp:**
   ```bash
   cd ~/CTIN-Smart-WiFi
   docker compose up -d --build
   docker compose logs -f fastapi-portal nginx
   ```
   > **Cảnh báo bảo mật log:** Tuyệt đối **không** sửa `nginx/nginx.conf` sang `$request_uri` vĩnh viễn để tránh ghi token/PII vào file log hệ thống. Toàn bộ query params của AP22 được bắt trực tiếp phía trình duyệt test lab.

2. **Bắt URL redirect thật bằng DevTools trên máy test lab (`Windows` / laptop):**
   - Kết nối vào **`CTIN-Lab-DemoA`**.
   - Mở trình duyệt, bật **DevTools (`F12`) -> tab `Network` -> tick `Preserve log`**.
   - Truy cập một URL HTTP chuẩn (ví dụ `http://neverssl.com` hoặc `http://captive.apple.com`) để kích hoạt redirect từ AP22.
   - Ghi lại nguyên văn URL chuyển hướng tới `https://<portal-domain>/portal/hpe_instant_on?...` (tách tên từng query parameter; **che/redaction giá trị `client_mac` thật** trước khi lưu vào tài liệu hoặc gửi lên chat).
   - Lặp lại y hệt khi kết nối vào **`CTIN-Lab-DemoB`** để kiểm tra tham số phân biệt 2 SSID/dự án (tên SSID, AP identifier, site token, hay URL path).

3. **Kiểm chứng sớm Fail-Closed & Cô lập mạng (`TC-C05`, `TC-C06` sơ bộ):**
   - **Fail-Closed khi Portal trả `503` (và khi dừng `docker compose stop fastapi-portal`):** Thử truy cập website ngoài từ máy khách trên Guest SSID — bắt buộc bị chặn Internet 100% (không được lọt mạng khi Portal lỗi).
   - **Cô lập mạng nội bộ:** Từ máy khách trên Guest SSID, thử `ping` / `curl` / `nc -zv` tới `CTIN-HCM-CORE.ctin.vn`, `<ap22-mgmt-ip>`, SSH VM (`22`), PostgreSQL (`5432`), và `UDP 1812/1813` — toàn bộ phải bị từ chối/timeout.

---

## Phần 4 — Phiếu ghi nhận kết quả đo `T08` & Đầu vào cổng duyệt PO (`T09`)

Điền đầy đủ các bảng dưới đây sau khi chạy `T07–T08` (đã **redaction** toàn bộ secret, IP nhạy cảm và MAC thật) để làm cơ sở cho **Chủ dự án / Reviewer tổng (PO)** chốt **T09** mở khóa lập trình `HpeInstantOnAdapter` (`T10`):

### 4.1. Thông số mạng & Cloud Portal thực tế (`lab-verified`)

| Hạng mục | Giá trị ghi nhận thực tế (đã redaction) | Trạng thái |
| :--- | :--- | :---: |
| **AP22 Hardware & Firmware** | `CNTGKPP0G4` / `R4W02A` / `APIN0505` · Firmware `3.4.2.0` · Uplink `CTIN-HCM-CORE.ctin.vn` | `lab-verified` |
| **Management Mode trên Cloud Portal** | `TBD / Pending Lab` *(Xác nhận `Private Network Mode` hay `Router Mode`)* | `TBD` |
| **FQDN `<portal-domain>` & `<lab-ip>`** | `TBD / Pending Lab` | `TBD` |
| **Chứng chỉ TLS đang dùng** | `TBD / Pending Lab` *(Public CA Let's Encrypt DNS-01 hay Local Lab Root CA)* | `TBD` |
| **Guest SSID & Guest VLAN ID** | `CTIN-Lab-DemoA` / `CTIN-Lab-DemoB` · VLAN `TBD / Pending Lab` | `TBD` |
| **`Allowed Domains` tối thiểu** | `TBD / Pending Lab` *(Tối thiểu `<portal-domain>`)* | `TBD` |
| **Fail-Open / Bypass đã tắt hoàn toàn?** | `TBD / Pending Lab` *(Kết quả test `TC-C05` sơ bộ: Chặn 100% khi `503`/stop container)* | `TBD` |
| **Cô lập Guest VLAN (`TC-C06` sơ bộ)** | `TBD / Pending Lab` *(Chặn nội bộ CTIN, SSH `22`, DB `5432`, AP mgmt, `1812/1813`)* | `TBD` |
| **Vị trí lưu Snapshot Rollback (`TC-E03`)** | `TBD / Pending Lab` *(Lưu nội bộ ngoài Git, đã redaction)* | `TBD` |

### 4.2. Bản đồ Query Parameters Redirect thật từ AP22 `3.4.2.0` -> `EntryContext` (`lab-verified` 15/12/2026)

| Trường `EntryContext` / Config | Tên tham số thật trên URL redirect AP22 | Ví dụ giá trị đã redaction | Ghi chú ánh xạ (`CTIN-Lab-DemoA` vs `CTIN-Lab-DemoB`) |
| :--- | :--- | :--- | :--- |
| `ap_identifier` | `site` + `network` (`<site>::<network>`) | `CTIN-SmartWiFi-Lab::Guest-Lab` | Khóa resolve tenant phía server trên `deployment_sites` |
| `ssid` | `network` | `Guest-Lab` (`CTIN-Lab-DemoA` / `CTIN-Lab-DemoB`) | Khóa tách ngữ cảnh `proj-demo-a` vs `proj-demo-b` |
| `client_mac` | `mac` | `52:b7:36:XX:XX:XX` (mask) | Hex chữ thường dấu `:` (URL-encoded `%3A`); băm HMAC-SHA256 |
| `client_ip` | `ip` | `172.16.0.30` | IP khách trong Guest subnet |
| `ap_mac_masked` | `apmac` | `a8:ba:25:XX:XX:XX` (mask OUI) | Khớp OUI `A8:BA:25` của `CNTGKPP0G4`; luôn mask khi lưu/log |
| `raw_grant_target` | `post` | `https://captive-2022.aio.cloudauth.net/cgi-bin/login` | Tham số `post` truyền hostname trần; ép whitelist `https` |
| `user_continue_url` | `url` | `http://neverssl.com/` | URL gốc khách định mở |
| `extra_params["cmd"]` | `cmd` | `login` | Kiểm tra hợp lệ `cmd == "login"` |

### 4.3. Kết quả đo cơ chế AAA, Log & Chốt quyết định PO (`T09`)

| Hạng mục kiểm chứng | Kết quả đo thực tế trên lab |
| :--- | :--- |
| **Cơ chế cấp quyền khả dụng trên AP22 `3.4.2.0`** | **Nhánh A (`Guest Authentication` + `RADIUS Profile` + `HTML_FORM_POST` tới `https://captive-2022.aio.cloudauth.net/cgi-bin/login` kèm `cmd=authenticate`, `user`, `password`)** · Đã đo CNA bật thành công trên Android & iOS thật (`15/12/2026`). |
| **Đích cấp quyền (`allowed_grant_hosts`)** | `["captive-2022.aio.cloudauth.net"]` |
| **Thời lượng phiên mạng (`Session-Timeout`)** | `900` giây (`15 phút`, trả về qua RADIUS `Access-Accept`) |
| **Nguồn xuất log AP22 / Cloud Portal & Múi giờ** | PostgreSQL `audit_events` + `radacct` (`Acct-Session-Id` Start/Stop) chuẩn UTC (`±5s` via `scripts/reconcile_and_redact_logs.py`) + Cloud Portal/AP22 |
| **Quyết định PO tại cổng `T09` (Mở khóa `T10`)** | `[x] Duyệt Nhánh A (RADIUS 1812/1813)` · `[ ] Duyệt Nhánh B (Browser-driven)` · Ngày/Người duyệt: `15/12/2026 — PO Approved` |
