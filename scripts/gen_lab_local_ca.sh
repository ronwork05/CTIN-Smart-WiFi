#!/usr/bin/env bash
set -euo pipefail

# Generate a Local Lab Root CA and sign a trusted server certificate WITH SAN
# for local E2E testing on ubuntu-docker-lab (zero public domain required).
# Compatible with modern iOS / Android / Windows TLS requirements when the
# public Root CA cert (lab-root-ca.crt ONLY) is installed on lab test devices.
# NEVER commit nginx/certs/ artifacts or share *.key files.

usage() {
    cat <<'EOF'
Usage: ./scripts/gen_lab_local_ca.sh <portal-domain> [--ip <lab-ip>] [--force] [--reset-ca]

Options:
  <portal-domain>   Lab portal FQDN (e.g. portal.lab.local)
  --ip <lab-ip>     Optional IPv4 SAN to include alongside DNS:<portal-domain>
  --force           Overwrite existing nginx/certs/portal.crt and nginx/certs/portal.key
  --reset-ca        Regenerate the Local Lab Root CA (nginx/certs/lab-ca/lab-root-ca.*)
EOF
}

if [[ $# -lt 1 ]]; then
    usage
    exit 1
fi

PORTAL_DOMAIN=""
LAB_IP=""
FORCE="false"
RESET_CA="false"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --ip)
            LAB_IP="${2:-}"
            shift 2
            ;;
        --force)
            FORCE="true"
            shift
            ;;
        --reset-ca)
            RESET_CA="true"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        -*)
            echo "ERROR: Unknown option: $1" >&2
            usage
            exit 1
            ;;
        *)
            if [[ -n "${PORTAL_DOMAIN}" ]]; then
                echo "ERROR: Unexpected positional argument: $1" >&2
                usage
                exit 1
            fi
            PORTAL_DOMAIN="$1"
            shift
            ;;
    esac
done

if [[ -z "${PORTAL_DOMAIN}" ]]; then
    echo "ERROR: <portal-domain> is required." >&2
    usage
    exit 1
fi

if [[ ! "${PORTAL_DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$ ]]; then
    echo "ERROR: Invalid <portal-domain> hostname: '${PORTAL_DOMAIN}'" >&2
    exit 1
fi

if [[ -n "${LAB_IP}" ]] && [[ ! "${LAB_IP}" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}$ ]]; then
    echo "ERROR: Invalid --ip IPv4 address: '${LAB_IP}'" >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CERT_DIR="${REPO_ROOT}/nginx/certs"
CA_DIR="${CERT_DIR}/lab-ca"
CA_KEY="${CA_DIR}/lab-root-ca.key"
CA_CRT="${CA_DIR}/lab-root-ca.crt"
CRT_PATH="${CERT_DIR}/portal.crt"
KEY_PATH="${CERT_DIR}/portal.key"

mkdir -p "${CERT_DIR}" "${CA_DIR}"
chmod 700 "${CA_DIR}"

if [[ ("${FORCE}" != "true") && (-e "${CRT_PATH}" || -e "${KEY_PATH}") ]]; then
    echo "ERROR: Server certificate or key already exists in ${CERT_DIR}." >&2
    echo "Pass --force to overwrite." >&2
    exit 1
fi

TMP_DIR="$(mktemp -d)"
cleanup() {
    rm -rf "${TMP_DIR}"
}
trap cleanup EXIT

if [[ "${RESET_CA}" == "true" || ! -f "${CA_KEY}" || ! -f "${CA_CRT}" ]]; then
    cat > "${TMP_DIR}/ca.cnf" <<'EOF'
[req]
distinguished_name = req_dn
x509_extensions = v3_ca
prompt = no

[req_dn]
CN = CTIN Smart WiFi PoC Lab Root CA

[v3_ca]
basicConstraints = critical,CA:TRUE,pathlen:0
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
EOF

    openssl req -x509 -new -nodes -newkey rsa:2048 -sha256 -days 365 \
        -keyout "${CA_KEY}" \
        -out "${CA_CRT}" \
        -config "${TMP_DIR}/ca.cnf"
    chmod 600 "${CA_KEY}"
    chmod 644 "${CA_CRT}"
    echo "[OK] Generated Local Lab Root CA: ${CA_CRT}"
else
    echo "[INFO] Reusing existing Local Lab Root CA: ${CA_CRT}"
fi

SAN_VALUE="DNS:${PORTAL_DOMAIN}"
if [[ -n "${LAB_IP}" ]]; then
    SAN_VALUE="${SAN_VALUE},IP:${LAB_IP}"
fi

cat > "${TMP_DIR}/server.cnf" <<EOF
[req]
distinguished_name = req_dn
prompt = no

[req_dn]
CN = ${PORTAL_DOMAIN}

[v3_server]
basicConstraints = critical,CA:FALSE
keyUsage = critical,digitalSignature,keyEncipherment
extendedKeyUsage = serverAuth
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
subjectAltName = ${SAN_VALUE}
EOF

openssl genrsa -out "${KEY_PATH}" 2048
chmod 600 "${KEY_PATH}"

openssl req -new -key "${KEY_PATH}" -out "${TMP_DIR}/server.csr" -config "${TMP_DIR}/server.cnf"
openssl x509 -req -in "${TMP_DIR}/server.csr" \
    -CA "${CA_CRT}" -CAkey "${CA_KEY}" -CAcreateserial -CAserial "${TMP_DIR}/ca.srl" \
    -out "${TMP_DIR}/server.crt" -days 365 -sha256 \
    -extfile "${TMP_DIR}/server.cnf" -extensions v3_server

cat "${TMP_DIR}/server.crt" "${CA_CRT}" > "${CRT_PATH}"
chmod 644 "${CRT_PATH}"

openssl verify -CAfile "${CA_CRT}" "${CRT_PATH}"

echo
echo "[OK] Generated CA-signed local lab certificate (fullchain):"
echo "  - Root CA cert : ${CA_CRT} (distribute ONLY this .crt to test devices if needed)"
echo "  - Fullchain    : ${CRT_PATH}"
echo "  - Private key  : ${KEY_PATH} (chmod 600)"
echo "  - SAN          : ${SAN_VALUE}"
echo
echo "SECURITY WARNING: NEVER commit nginx/certs/ files or share lab-root-ca.key / portal.key."
