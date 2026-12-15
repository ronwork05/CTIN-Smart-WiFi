#!/usr/bin/env bash
set -euo pipefail

# Generate a self-signed TLS certificate WITH SAN for ubuntu-docker-lab smoke-testing ONLY.
# Real HPE Instant On AP22 CNA testing across iOS / Android / Windows requires a trusted CA cert
# approved by PO (with Network advisory from Anh Nam as needed). NEVER commit *.crt or *.key files to Git.

usage() {
    cat <<'EOF'
Usage: ./scripts/gen_lab_tls_cert.sh <portal-domain> [--force]

Arguments:
  <portal-domain>   Lab portal FQDN placeholder/agreed hostname (e.g. <portal-domain>)
  --force           Overwrite existing nginx/certs/portal.crt and nginx/certs/portal.key
EOF
}

if [[ $# -lt 1 || $# -gt 2 ]]; then
    usage
    exit 1
fi

PORTAL_DOMAIN="$1"
FORCE="false"
if [[ $# -eq 2 ]]; then
    if [[ "$2" == "--force" ]]; then
        FORCE="true"
    else
        usage
        exit 1
    fi
fi

# Reject placeholders, schemes, slashes, whitespace, or invalid hostnames
if [[ ! "${PORTAL_DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$ ]]; then
    echo "ERROR: Invalid <portal-domain> hostname: '${PORTAL_DOMAIN}'" >&2
    echo "Provide a valid FQDN without scheme/path (e.g. portal.lab.example)." >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CERT_DIR="${REPO_ROOT}/nginx/certs"
CRT_PATH="${CERT_DIR}/portal.crt"
KEY_PATH="${CERT_DIR}/portal.key"

mkdir -p "${CERT_DIR}"

if [[ ("${FORCE}" != "true") && (-e "${CRT_PATH}" || -e "${KEY_PATH}") ]]; then
    echo "ERROR: Certificate or key already exists in ${CERT_DIR}." >&2
    echo "Pass --force to overwrite." >&2
    exit 1
fi

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout "${KEY_PATH}" \
    -out "${CRT_PATH}" \
    -subj "/CN=${PORTAL_DOMAIN}" \
    -addext "subjectAltName=DNS:${PORTAL_DOMAIN}"

chmod 600 "${KEY_PATH}"
chmod 644 "${CRT_PATH}"

echo
echo "[OK] Generated self-signed smoke-test certificate:"
echo "  - Certificate: ${CRT_PATH}"
echo "  - Private key: ${KEY_PATH} (chmod 600)"
echo "  - SAN        : DNS:${PORTAL_DOMAIN}"
echo
echo "WARNING: Self-signed certificates are ONLY for local smoke-testing on ubuntu-docker-lab."
echo "For real AP22 CNA verification (iOS / Android / Windows), replace with a trusted CA cert"
echo "approved by PO (with Network advisory from Anh Nam as needed). NEVER commit nginx/certs/*.crt or *.key to Git."
