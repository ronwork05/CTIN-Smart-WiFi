#!/usr/bin/env bash
set -euo pipefail

# Verify CTIN Smart WiFi V1.0 (PoC) Branch A + FreeRADIUS (UDP 1812/1813) readiness:
# 1. docker compose --profile radius config & running containers
# 2. PostgreSQL schema (001..004: radacct, radpostauth, 3 hpe_instant_on lab sites)
# 3. FreeRADIUS config check (radiusd -C)
# 4. Pre-consent Fail-Closed RADIUS reject (INIT session cannot auth) + Consent HTML_FORM_POST
# 5. Post-consent RADIUS Access-Accept + Session-Timeout & bad-password Access-Reject
# 6. Declined session Fail-Closed RADIUS Access-Reject (CTIN-Lab-DemoB)
# 7. RADIUS Accounting Start / Interim-Update / Stop (UDP 1813, RFC 2866) & radacct/radpostauth audit
# 8. Log hygiene (no raw synthetic MAC or session_token in fastapi-portal logs)

usage() {
    cat <<'EOF'
Usage: ./scripts/verify_branch_a_radius.sh --domain <portal-domain> [--ip <lab-ip>] [--cacert <ca.crt> | --insecure]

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

CURL_ARGS=(-sS -D - -o /tmp/ctin_radius_verify_body.tmp)
if [[ -n "${LAB_IP}" ]]; then
    CURL_ARGS+=(--resolve "${PORTAL_DOMAIN}:443:${LAB_IP}")
fi

if [[ -n "${CACERT_PATH}" ]]; then
    echo "[INFO] Verifying TLS certificate chain against CA: ${CACERT_PATH}"
    CURL_ARGS+=(--cacert "${CACERT_PATH}")
elif [[ "${INSECURE}" == "true" ]]; then
    echo "[WARN] --insecure enabled: TLS certificate trust is NOT verified (smoke-test only)."
    CURL_ARGS+=(-k)
fi

cleanup() {
    rm -f /tmp/ctin_radius_verify_body.tmp /tmp/ctin_radius_verify_headers.tmp
}
trap cleanup EXIT

run_http_check() {
    local name="$1"
    local url="$2"
    local expected_status="$3"
    shift 3
    local extra_headers=("$@")

    local resp_headers="/tmp/ctin_radius_verify_headers.tmp"
    local resp_body="/tmp/ctin_radius_verify_body.tmp"

    if [[ ${#extra_headers[@]} -gt 0 ]]; then
        curl "${CURL_ARGS[@]}" "${extra_headers[@]}" "${url}" > "${resp_headers}"
    else
        curl "${CURL_ARGS[@]}" "${url}" > "${resp_headers}"
    fi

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

run_radtest() {
    local radius_user="$1"
    local radius_pass="$2"
    docker compose exec -T freeradius sh -c 'radtest "$1" "$2" 127.0.0.1 0 "$RADIUS_SHARED_SECRET"' _ "${radius_user}" "${radius_pass}" 2>&1 || true
}

send_radacct_packet() {
    local acct_status_type="$1"
    local radius_user="$2"
    local acct_session_id="$3"
    local extra_attrs="$4"

    local payload
    payload="Acct-Status-Type = ${acct_status_type}
NAS-IP-Address = 127.0.0.1
User-Name = \"${radius_user}\"
Acct-Session-Id = \"${acct_session_id}\"
Acct-Unique-Session-Id = \"uniq-${acct_session_id}\"
Acct-Authentic = RADIUS
Calling-Station-Id = \"02-00-00-00-00-01\"
Called-Station-Id = \"02-aa-bb-xx-xx-xx:CTIN-Lab-DemoA\"
Framed-IP-Address = 172.16.0.30"
    if [[ -n "${extra_attrs}" ]]; then
        payload="${payload}
${extra_attrs}"
    fi

    printf '%s\n' "${payload}" | docker compose exec -T freeradius sh -c 'radclient -x 127.0.0.1:1813 acct "$RADIUS_SHARED_SECRET"'
}

psql_query() {
    local sql="$1"
    docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "$1"' _ "${sql}" | tr -d '[:space:]'
}

echo "== 1. Validate docker compose --profile radius config & running services =="
docker compose --profile radius config --quiet
RUNNING_SERVICES="$(docker compose --profile radius ps --services --status running)"
for svc in postgres fastapi-portal nginx freeradius; do
    if ! echo "${RUNNING_SERVICES}" | grep -qx "${svc}"; then
        echo "[FAIL] Service '${svc}' is not running. Start stack with: docker compose --profile radius up -d --build" >&2
        exit 1
    fi
done
echo "[PASS] Compose --profile radius config and 4 services running"

echo "== 2. Verify PostgreSQL 001..004 schema (radacct, radpostauth, AP22 sites) =="
RADACCT_TBL="$(psql_query "SELECT COALESCE(to_regclass('public.radacct')::text, '');")"
RADPOSTAUTH_TBL="$(psql_query "SELECT COALESCE(to_regclass('public.radpostauth')::text, '');")"
if [[ -z "${RADACCT_TBL}" || -z "${RADPOSTAUTH_TBL}" ]]; then
    echo "[FAIL] Missing radacct/radpostauth tables. If upgrading an existing postgres_data volume, run 'docker compose down -v' before 'up' or apply app/db/sql/003_radius_accounting.sql manually." >&2
    exit 1
fi
AP22_SITE_COUNT="$(psql_query "SELECT COUNT(*) FROM deployment_sites WHERE vendor = 'hpe_instant_on' AND is_active = TRUE AND site_code IN ('site-a-ap22-lab', 'site-b-ap22-lab', 'site-guest-lab-ap22');")"
if [[ "${AP22_SITE_COUNT}" != "3" ]]; then
    echo "[FAIL] Expected 3 active AP22 Branch A deployment_sites, found '${AP22_SITE_COUNT}'. Apply app/db/sql/004_seed_ap22_lab.sql or recreate volume via 'docker compose down -v'." >&2
    exit 1
fi
echo "[PASS] PostgreSQL radacct, radpostauth, and 3 AP22 Branch A sites verified"

echo "== 3. Validate FreeRADIUS configuration (radiusd -C) =="
docker compose exec -T freeradius radiusd -C >/dev/null
echo "[PASS] FreeRADIUS radiusd -C OK"

echo "== 4. Verify AP22 Branch A Entry (CTIN-Lab-DemoA) & Pre-Consent Fail-Closed Reject =="
SYNTHETIC_MAC="02:00:00:00:00:01"
run_http_check \
    "GET /portal/hpe_instant_on (CTIN-Lab-DemoA)" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on?cmd=login&network=CTIN-Lab-DemoA&site=CTIN-SmartWiFi-Lab&post=captive-2022.aio.cloudauth.net&mac=${SYNTHETIC_MAC}&url=http%3A%2F%2Fneverssl.com%2F" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_radius_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-a" /tmp/ctin_radius_verify_body.tmp
grep -q "site-a-ap22-lab" /tmp/ctin_radius_verify_body.tmp
TOKEN_A="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["session_token"])' < /tmp/ctin_radius_verify_body.tmp)"
RADIUS_USER_A="ctin-${TOKEN_A:0:16}"

PRE_CONSENT_RAD="$(run_radtest "${RADIUS_USER_A}" "${TOKEN_A}")"
if echo "${PRE_CONSENT_RAD}" | grep -q "Received Access-Accept"; then
    echo "[FAIL] Unconsented INIT session received Access-Accept (Fail-Closed violation)!" >&2
    exit 1
fi
if ! echo "${PRE_CONSENT_RAD}" | grep -q "Received Access-Reject"; then
    echo "[FAIL] Expected Access-Reject for unconsented INIT session, got unexpected output." >&2
    echo "${PRE_CONSENT_RAD}" >&2
    exit 1
fi
echo "[PASS] Pre-consent INIT session rejected by FreeRADIUS (Received Access-Reject)"

run_http_check \
    "POST /portal/decision (CTIN-Lab-DemoA consent -> HTML_FORM_POST)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "200" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_A}" \
    --data-urlencode "decision=consent"
assert_header_absent /tmp/ctin_radius_verify_headers.tmp "Location"
assert_header_contains /tmp/ctin_radius_verify_headers.tmp "Cache-Control" "no-store"
grep -q "https://captive-2022.aio.cloudauth.net/cgi-bin/login" /tmp/ctin_radius_verify_body.tmp
grep -q 'name="cmd" value="authenticate"' /tmp/ctin_radius_verify_body.tmp

echo "== 5. Verify Post-Consent RADIUS Access-Accept + Session-Timeout & Bad-Password Reject =="
POST_CONSENT_RAD="$(run_radtest "${RADIUS_USER_A}" "${TOKEN_A}")"
if ! echo "${POST_CONSENT_RAD}" | grep -q "Received Access-Accept"; then
    echo "[FAIL] Consented GRANT_INITIATED session did not receive Access-Accept!" >&2
    echo "${POST_CONSENT_RAD}" >&2
    exit 1
fi
if ! echo "${POST_CONSENT_RAD}" | grep -q "Session-Timeout ="; then
    echo "[FAIL] Access-Accept missing Session-Timeout attribute!" >&2
    echo "${POST_CONSENT_RAD}" >&2
    exit 1
fi
echo "[PASS] Post-consent RADIUS Access-Accept with Session-Timeout verified"

BAD_PASS_RAD="$(run_radtest "${RADIUS_USER_A}" "wrong-password-fail-closed")"
if echo "${BAD_PASS_RAD}" | grep -q "Received Access-Accept" || ! echo "${BAD_PASS_RAD}" | grep -q "Received Access-Reject"; then
    echo "[FAIL] Bad password did not produce Access-Reject!" >&2
    exit 1
fi
echo "[PASS] Wrong password rejected by FreeRADIUS (Received Access-Reject)"

echo "== 6. Verify Declined Session (CTIN-Lab-DemoB) Fail-Closed RADIUS Reject =="
run_http_check \
    "GET /portal/hpe_instant_on (CTIN-Lab-DemoB)" \
    "https://${PORTAL_DOMAIN}/portal/hpe_instant_on?cmd=login&network=CTIN-Lab-DemoB&site=CTIN-SmartWiFi-Lab&post=captive-2022.aio.cloudauth.net" \
    "200" \
    -H "Accept: application/json"
assert_header_contains /tmp/ctin_radius_verify_headers.tmp "Cache-Control" "no-store"
grep -q "proj-demo-b" /tmp/ctin_radius_verify_body.tmp
grep -q "site-b-ap22-lab" /tmp/ctin_radius_verify_body.tmp
TOKEN_B="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["session_token"])' < /tmp/ctin_radius_verify_body.tmp)"
RADIUS_USER_B="ctin-${TOKEN_B:0:16}"

run_http_check \
    "POST /portal/decision (CTIN-Lab-DemoB decline)" \
    "https://${PORTAL_DOMAIN}/portal/decision" \
    "200" \
    -X POST \
    --data-urlencode "session_token=${TOKEN_B}" \
    --data-urlencode "decision=decline" \
    -H "Accept: application/json"
assert_header_absent /tmp/ctin_radius_verify_headers.tmp "Location"

DECLINE_RAD="$(run_radtest "${RADIUS_USER_B}" "${TOKEN_B}")"
if echo "${DECLINE_RAD}" | grep -q "Received Access-Accept" || ! echo "${DECLINE_RAD}" | grep -q "Received Access-Reject"; then
    echo "[FAIL] Declined session did not produce Access-Reject!" >&2
    exit 1
fi
echo "[PASS] Declined session rejected by FreeRADIUS (Received Access-Reject)"

echo "== 7. Verify RADIUS Accounting Start / Interim-Update / Stop (UDP 1813) & DB Audit =="
ACCT_SESSION_ID="ctin-smoke-$(date -u +%Y%m%d%H%M%S)"
send_radacct_packet "Start" "${RADIUS_USER_A}" "${ACCT_SESSION_ID}" "" >/dev/null
send_radacct_packet "Interim-Update" "${RADIUS_USER_A}" "${ACCT_SESSION_ID}" "Acct-Session-Time = 15
Acct-Input-Octets = 512
Acct-Output-Octets = 1024" >/dev/null
send_radacct_packet "Stop" "${RADIUS_USER_A}" "${ACCT_SESSION_ID}" "Acct-Session-Time = 30
Acct-Input-Octets = 1024
Acct-Output-Octets = 2048
Acct-Terminate-Cause = Session-Timeout" >/dev/null

RADACCT_MATCH="$(psql_query "SELECT COUNT(*) FROM radacct WHERE acctsessionid = '${ACCT_SESSION_ID}' AND username = '${RADIUS_USER_A}' AND acctstarttime IS NOT NULL AND acctupdatetime IS NOT NULL AND acctstoptime IS NOT NULL AND acctterminatecause = 'Session-Timeout';")"
if [[ "${RADACCT_MATCH}" != "1" ]]; then
    echo "[FAIL] radacct missing Start/Interim-Update/Stop row for Acct-Session-Id=${ACCT_SESSION_ID}" >&2
    exit 1
fi

UNREDACTED_PASS_COUNT="$(psql_query "SELECT COUNT(*) FROM radpostauth WHERE pass <> '[REDACTED]';")"
if [[ "${UNREDACTED_PASS_COUNT}" != "0" ]]; then
    echo "[FAIL] Found non-redacted password in radpostauth!" >&2
    exit 1
fi

ACCEPT_CNT="$(psql_query "SELECT COUNT(*) FROM radpostauth WHERE username = '${RADIUS_USER_A}' AND reply = 'Access-Accept';")"
REJECT_CNT="$(psql_query "SELECT COUNT(*) FROM radpostauth WHERE username = '${RADIUS_USER_A}' AND reply = 'Access-Reject';")"
if [[ "${ACCEPT_CNT}" -lt 1 || "${REJECT_CNT}" -lt 1 ]]; then
    echo "[FAIL] Expected radpostauth to record both Access-Accept and Access-Reject for ${RADIUS_USER_A}" >&2
    exit 1
fi
echo "[PASS] radacct Start/Interim-Update/Stop & radpostauth [REDACTED] hygiene verified"

echo "== 8. Verify log hygiene (no raw synthetic MAC or session_token in fastapi-portal logs) =="
PORTAL_LOGS="$(docker compose logs --tail=150 fastapi-portal 2>&1 || true)"
if echo "${PORTAL_LOGS}" | grep -i -q "${SYNTHETIC_MAC}"; then
    echo "[FAIL] Raw synthetic MAC found in fastapi-portal logs!" >&2
    exit 1
fi
if echo "${PORTAL_LOGS}" | grep -F -q "${TOKEN_A}" || echo "${PORTAL_LOGS}" | grep -F -q "${TOKEN_B}"; then
    echo "[FAIL] Raw session_token found in fastapi-portal logs!" >&2
    exit 1
fi
echo "[PASS] No raw client MAC or session_token exposed in recent fastapi-portal logs"

echo
echo "ALL BRANCH A + FREERADIUS VERIFICATION CHECKS PASSED for https://${PORTAL_DOMAIN}/portal"
