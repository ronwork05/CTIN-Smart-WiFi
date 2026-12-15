#!/usr/bin/env bash
set -euo pipefail

# Verify CTIN Smart WiFi V1.0 (PoC) Portal URL readiness on ubuntu-docker-lab:
# - UTC clock & NTP sync
# - docker compose config & nginx -t
# - TLS 1.2/1.3 handshake on port 443
# - /healthz, /portal (proj-demo-a & proj-demo-b), Open Redirect 403, Fail-Closed 503 + headers
# - Log hygiene (no raw synthetic client MAC)

usage() {
    cat <<'EOF'
Usage: ./scripts/verify_portal_url.sh --domain <portal-domain> [--ip <lab-ip>] [--cacert <ca.crt> | --insecure]

Options:
  --domain <portal-domain>   Required FQDN of the portal URL (https://<portal-domain>/portal)
  --ip <lab-ip>              Optional IP of ubuntu-docker-lab (uses curl --resolve if DNS is not set)
  --cacert <ca.crt>          Verify TLS against a trusted/local Root CA certificate
  --insecure                 Pass -k to curl (ONLY for self-signed smoke-test; omit for trusted CA)
EOF
}

PORTAL_DOMAIN=""
LAB_IP=""
CACERT_PATH=""
INSECURE="false"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --domain)
            PORTAL_DOMAIN="${2:-}"
            shift 2
            ;;
        --ip)
            LAB_IP="${2:-}"
            shift 2
            ;;
        --cacert)
            CACERT_PATH="${2:-}"
            shift 2
            ;;
        --insecure)
            INSECURE="true"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "ERROR: Unknown argument: $1" >&2
            usage
            exit 1
            ;;
    esac
done

if [[ -z "${PORTAL_DOMAIN}" ]]; then
    echo "ERROR: --domain <portal-domain> is required." >&2
    usage
    exit 1
fi

if [[ ! "${PORTAL_DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$ ]]; then
    echo "ERROR: Invalid --domain value: '${PORTAL_DOMAIN}'" >&2
    exit 1
fi

if [[ -n "${CACERT_PATH}" && "${INSECURE}" == "true" ]]; then
    echo "ERROR: Cannot combine --cacert and --insecure." >&2
    exit 1
fi

if [[ -n "${CACERT_PATH}" && ! -f "${CACERT_PATH}" ]]; then
    echo "ERROR: --cacert file not found: '${CACERT_PATH}'" >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

CURL_ARGS=(-sS -D - -o /tmp/ctin_verify_body.tmp)
if [[ -n "${LAB_IP}" ]]; then
    CURL_ARGS+=(--resolve "${PORTAL_DOMAIN}:443:${LAB_IP}")
    TLS_TARGET="${LAB_IP}:443"
else
    TLS_TARGET="${PORTAL_DOMAIN}:443"
fi

if [[ -n "${CACERT_PATH}" ]]; then
    echo "[INFO] Verifying TLS certificate chain against CA: ${CACERT_PATH}"
    CURL_ARGS+=(--cacert "${CACERT_PATH}")
elif [[ "${INSECURE}" == "true" ]]; then
    echo "[WARN] --insecure enabled: TLS certificate trust is NOT verified (smoke-test only)."
    CURL_ARGS+=(-k)
fi

cleanup() {
    rm -f /tmp/ctin_verify_body.tmp /tmp/ctin_verify_headers.tmp
}
trap cleanup EXIT

run_http_check() {
    local name="$1"
    local url="$2"
    local expected_status="$3"
    shift 3
    local extra_headers=("$@")

    local resp_headers="/tmp/ctin_verify_headers.tmp"
    local resp_body="/tmp/ctin_verify_body.tmp"

    if [[ ${#extra_headers[@]} -gt 0 ]]; then
        curl "${CURL_ARGS[@]}" "${extra_headers[@]}" "${url}" > "${resp_headers}"
    else
        curl "${CURL_ARGS[@]}" "${url}" > "${resp_headers}"
    fi

    # Normalize CRLF headers from HTTP responses
    tr -d '\r' < "${resp_headers}" > "${resp_headers}.lf"
    mv "${resp_headers}.lf" "${resp_headers}"

    local actual_status
    actual_status="$(awk 'NR==1 {print $2}' "${resp_headers}")"
    if [[ "${actual_status}" != "${expected_status}" ]]; then
        echo "[FAIL] ${name}: expected HTTP ${expected_status}, got ${actual_status}" >&2
        cat "${resp_headers}" >&2
        cat "${resp_body}" >&2
        exit 1
    fi
    echo "[PASS] ${name}: HTTP ${actual_status}"
}

assert_header_contains() {
    local file="$1"
    local header_name="$2"
    local expected_substr="$3"
    if ! grep -i -E "^${header_name}:.*${expected_substr}" "${file}" >/dev/null; then
        echo "[FAIL] Missing or unexpected header '${header_name}' (expected '${expected_substr}')" >&2
        cat "${file}" >&2
        exit 1
    fi
}

assert_header_absent() {
    local file="$1"
    local header_name="$2"
    if grep -i -E "^${header_name}:" "${file}" >/dev/null; then
        echo "[FAIL] Unexpected header '${header_name}' present (Fail-Closed / Open Redirect violation)" >&2
        cat "${file}" >&2
        exit 1
    fi
}

echo "== 1. Check UTC clock & NTP synchronization =="
if command -v timedatectl >/dev/null 2>&1; then
    TIMEDATE_OUT="$(timedatectl status || true)"
    echo "${TIMEDATE_OUT}" | grep -E "Time zone:|NTP service:|System clock synchronized:" || true
    if ! echo "${TIMEDATE_OUT}" | grep -q "Etc/UTC"; then
        echo "[WARN] System time zone is not Etc/UTC (required for UTC ±5s log reconciliation)." >&2
    fi
else
    echo "[WARN] timedatectl not found; skipping host NTP check."
fi

echo "== 2. Validate docker-compose.yml (quiet, no secret output) =="
docker compose config --quiet
echo "[PASS] docker compose config OK"

echo "== 3. Validate Nginx configuration inside container =="
docker compose exec -T nginx nginx -t
echo "[PASS] nginx -t OK"

echo "== 4. Verify TLS 1.2/1.3 handshake & certificate SAN on 443 =="
if [[ -n "${CACERT_PATH}" ]]; then
    TLS_FULL_OUTPUT="$(
        openssl s_client -connect "${TLS_TARGET}" -servername "${PORTAL_DOMAIN}" -CAfile "${CACERT_PATH}" -verify_return_error </dev/null 2>&1 || true
    )"
    if ! echo "${TLS_FULL_OUTPUT}" | grep -q "Verify return code: 0 (ok)"; then
        echo "[FAIL] TLS certificate chain verification failed against ${CACERT_PATH}" >&2
        echo "${TLS_FULL_OUTPUT}" >&2
        exit 1
    fi
    TLS_CERT_INFO="$(
        echo "${TLS_FULL_OUTPUT}" | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
    )"
else
    TLS_CERT_INFO="$(
        openssl s_client -connect "${TLS_TARGET}" -servername "${PORTAL_DOMAIN}" </dev/null 2>/dev/null \
            | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
    )"
fi
echo "${TLS_CERT_INFO}"
if ! echo "${TLS_CERT_INFO}" | grep -q "${PORTAL_DOMAIN}"; then
    echo "[FAIL] Certificate subject/SAN does not mention ${PORTAL_DOMAIN}" >&2
    exit 1
fi
echo "[PASS] TLS handshake & SAN check OK"

echo "== 5. Verify GET /healthz =="
run_http_check "GET /healthz" "https://${PORTAL_DOMAIN}/healthz" "200"
assert_header_contains /tmp/ctin_verify_headers.tmp "X-Request-ID" ".+"
assert_header_contains /tmp/ctin_verify_headers.tmp "X-Content-Type-Options" "nosniff"
if ! grep -q '"ok"' /tmp/ctin_verify_body.tmp; then
    echo "[FAIL] /healthz body does not contain '\"ok\"'" >&2
    cat /tmp/ctin_verify_body.tmp >&2
    exit 1
fi

echo "== 6. Verify GET /portal for proj-demo-a (mock-ap-01, synthetic test MAC) =="
SYNTHETIC_MAC="02:00:00:00:00:01"
run_http_check \
    "GET /portal (proj-demo-a)" \
    "https://${PORTAL_DOMAIN}/portal?ap_id=mock-ap-01&grant_url=https%3A%2F%2Fmock-ap.local%2Fgrant&client_mac=${SYNTHETIC_MAC}" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-a" /tmp/ctin_verify_body.tmp
grep -q "site-a-lab-01" /tmp/ctin_verify_body.tmp
TOKEN_A="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["session_token"])' < /tmp/ctin_verify_body.tmp)"
echo "[PASS] Multi-tenant context proj-demo-a / site-a-lab-01 verified"

echo "== 7. Verify GET /portal for proj-demo-b (mock-ap-02) =="
run_http_check \
    "GET /portal (proj-demo-b)" \
    "https://${PORTAL_DOMAIN}/portal?ap_id=mock-ap-02&grant_url=https%3A%2F%2Fmock-ap.local%2Fgrant" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-b" /tmp/ctin_verify_body.tmp
grep -q "site-b-lab-02" /tmp/ctin_verify_body.tmp
TOKEN_B="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["session_token"])' < /tmp/ctin_verify_body.tmp)"
echo "[PASS] Multi-tenant context proj-demo-b / site-b-lab-02 verified"

echo "== 8. Verify Open Redirect protection (HTTP 403, no Location) =="
run_http_check \
    "Open Redirect reject" \
    "https://${PORTAL_DOMAIN}/portal?ap_id=mock-ap-01&grant_url=https%3A%2F%2Fevil.example%2Fgrant" \
    "403"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

echo "== 9. Verify Fail-Closed /portal/unregistered_vendor (HTTP 503) & AP22 Branch A /portal/hpe_instant_on =="
run_http_check \
    "Fail-Closed unregistered vendor" \
    "https://${PORTAL_DOMAIN}/portal/unregistered_vendor" \
    "503"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
assert_header_contains /tmp/ctin_verify_headers.tmp "X-Content-Type-Options" "nosniff"
assert_header_contains /tmp/ctin_verify_headers.tmp "X-Frame-Options" "DENY"
assert_header_contains /tmp/ctin_verify_headers.tmp "Referrer-Policy" "no-referrer"
assert_header_contains /tmp/ctin_verify_headers.tmp "X-Request-ID" ".+"

run_http_check \
    "Fail-Closed hpe_instant_on missing params" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on" \
    "400"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

run_http_check \
    "Fail-Closed hpe_instant_on Open Redirect" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on?cmd=login&network=Guest-Lab&site=CTIN-SmartWiFi-Lab&post=evil.example" \
    "403"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

run_http_check \
    "GET /portal/hpe_instant_on (CTIN-Lab-DemoA -> proj-demo-a)" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on?cmd=login&network=CTIN-Lab-DemoA&site=CTIN-SmartWiFi-Lab&post=captive-2022.aio.cloudauth.net&mac=${SYNTHETIC_MAC}&url=http%3A%2F%2Fneverssl.com%2F" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-a" /tmp/ctin_verify_body.tmp
grep -q "site-a-ap22-lab" /tmp/ctin_verify_body.tmp
TOKEN_HPE_A="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["session_token"])' < /tmp/ctin_verify_body.tmp)"

run_http_check \
    "GET /portal/hpe_instant_on (CTIN-Lab-DemoB -> proj-demo-b)" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on?cmd=login&network=CTIN-Lab-DemoB&site=CTIN-SmartWiFi-Lab&post=captive-2022.aio.cloudauth.net" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-b" /tmp/ctin_verify_body.tmp
grep -q "site-b-ap22-lab" /tmp/ctin_verify_body.tmp

run_http_check \
    "POST /portal/decision (AP22 Branch A consent -> HTML_FORM_POST)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "200" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_HPE_A}" \
    --data-urlencode "decision=consent"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"
grep -q "https://captive-2022.aio.cloudauth.net/cgi-bin/login" /tmp/ctin_verify_body.tmp
grep -q 'name="cmd" value="authenticate"' /tmp/ctin_verify_body.tmp

echo "== 10. Verify Full Decision Flow E2E (Consent 302, Decline 200, Anti-Replay 403) =="
run_http_check \
    "POST /portal/decision (consent)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "302" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_A}" \
    --data-urlencode "decision=consent"
assert_header_contains /tmp/ctin_verify_headers.tmp "Location" "https://mock-ap\.local/grant"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

run_http_check \
    "POST /portal/decision (replay consent blocked)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "403" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_A}" \
    --data-urlencode "decision=consent"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

run_http_check \
    "POST /portal/decision (decline)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "200" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_B}" \
    --data-urlencode "decision=decline" \
    -H "Accept: application/json"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

run_http_check \
    "POST /portal/decision (replay after decline blocked)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "403" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_B}" \
    --data-urlencode "decision=consent"
assert_header_absent /tmp/ctin_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_verify_headers.tmp "Cache-Control" "no-store"

echo "== 11. Verify log hygiene (no raw client MAC or session_token in fastapi-portal logs) =="
PORTAL_LOGS="$(docker compose logs --tail=100 fastapi-portal 2>&1 || true)"
if echo "${PORTAL_LOGS}" | grep -i -q "${SYNTHETIC_MAC}"; then
    echo "[FAIL] Raw synthetic MAC found in fastapi-portal logs!" >&2
    exit 1
fi
if echo "${PORTAL_LOGS}" | grep -F -q "${TOKEN_A}" || echo "${PORTAL_LOGS}" | grep -F -q "${TOKEN_B}" || echo "${PORTAL_LOGS}" | grep -F -q "${TOKEN_HPE_A}"; then
    echo "[FAIL] Raw session_token found in fastapi-portal logs!" >&2
    exit 1
fi
echo "[PASS] No raw client MAC or session_token exposed in recent fastapi-portal logs"

echo
echo "ALL PORTAL URL READINESS CHECKS PASSED for https://${PORTAL_DOMAIN}/portal"
