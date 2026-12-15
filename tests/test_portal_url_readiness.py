"""Tests for Portal URL readiness: Nginx hardening, Compose isolation, scripts, and runbook hygiene."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_TEST_MACS = {"02:00:00:00:00:01"}


def _extract_location_block(conf_text: str, marker: str) -> str:
    start = conf_text.find(marker)
    assert start != -1, f"Missing block {marker!r} in nginx/conf.d/portal.conf"
    brace_open = conf_text.find("{", start)
    assert brace_open != -1
    depth = 0
    for idx in range(brace_open, len(conf_text)):
        if conf_text[idx] == "{":
            depth += 1
        elif conf_text[idx] == "}":
            depth -= 1
            if depth == 0:
                return conf_text[brace_open : idx + 1]
    raise AssertionError(f"Unclosed block {marker!r} in nginx/conf.d/portal.conf")


def test_nginx_main_conf_logs_uri_without_query_string_or_server_tokens() -> None:
    nginx_conf = (REPO_ROOT / "nginx" / "nginx.conf").read_text(encoding="utf-8")

    assert "server_tokens off;" in nginx_conf
    assert "map $http_x_request_id $req_id" in nginx_conf
    assert "log_format json_utc" in nginx_conf
    assert '"uri":"$uri"' in nginx_conf
    assert "$request_uri" not in nginx_conf
    assert "$args" not in nginx_conf


def test_nginx_portal_conf_enforces_tls_headers_and_fail_closed_block() -> None:
    portal_conf = (REPO_ROOT / "nginx" / "conf.d" / "portal.conf").read_text(encoding="utf-8")

    assert "listen 443 ssl;" in portal_conf
    assert "server_name _;" in portal_conf
    assert "TLSv1.2 TLSv1.3" in portal_conf
    assert "proxy_pass http://fastapi_portal_upstream;" in portal_conf
    assert "X-Forwarded-For" in portal_conf
    assert "X-Forwarded-Proto https;" in portal_conf
    assert "X-Request-ID" in portal_conf
    assert "proxy_redirect off;" in portal_conf
    assert "proxy_intercept_errors on;" in portal_conf
    assert "error_page 502 503 504 =503 @fail_closed;" in portal_conf

    fail_closed_block = _extract_location_block(portal_conf, "location @fail_closed")
    assert 'X-Content-Type-Options "nosniff" always;' in fail_closed_block
    assert 'X-Frame-Options "DENY" always;' in fail_closed_block
    assert 'Referrer-Policy "no-referrer" always;' in fail_closed_block
    assert "X-Request-ID $req_id always;" in fail_closed_block
    assert 'Cache-Control "no-store" always;' in fail_closed_block
    assert "return 503" in fail_closed_block


def test_docker_compose_yaml_enforces_network_isolation_and_healthcheck() -> None:
    compose = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))

    assert compose["networks"]["internal_db_net"]["internal"] is True

    services = compose["services"]
    nginx_svc = services["nginx"]
    assert nginx_svc["ports"] == ["443:443"]
    assert "./nginx/certs:/etc/nginx/certs:ro" in nginx_svc["volumes"]

    pg_svc = services["postgres"]
    assert "ports" not in pg_svc
    assert pg_svc["networks"] == ["internal_db_net"]

    radius_svc = services["freeradius"]
    assert radius_svc["profiles"] == ["radius"]

    fastapi_svc = services["fastapi-portal"]
    assert "healthcheck" in fastapi_svc
    assert any("/healthz" in str(part) for part in fastapi_svc["healthcheck"]["test"])


def test_lab_scripts_use_lf_endings_and_safe_checks() -> None:
    gen_path = REPO_ROOT / "scripts" / "gen_lab_tls_cert.sh"
    gen_ca_path = REPO_ROOT / "scripts" / "gen_lab_local_ca.sh"
    verify_path = REPO_ROOT / "scripts" / "verify_portal_url.sh"

    for script_path in (gen_path, gen_ca_path, verify_path):
        raw = script_path.read_bytes()
        assert b"\r\n" not in raw, f"{script_path.name} must use LF line endings for Ubuntu"
        text = raw.decode("utf-8")
        assert text.startswith("#!/usr/bin/env bash\n")
        assert "set -euo pipefail" in text

    gen_text = gen_path.read_text(encoding="utf-8")
    assert "subjectAltName=DNS:" in gen_text
    assert "chmod 600" in gen_text

    verify_text = verify_path.read_text(encoding="utf-8")
    for expected in (
        "/healthz",
        "/portal",
        "/portal/hpe_instant_on",
        "evil.example",
        "docker compose config --quiet",
        "nginx -t",
    ):
        assert expected in verify_text


def test_runbook_and_scripts_contain_no_secrets_or_real_macs() -> None:
    runbook_path = REPO_ROOT / "docs" / "lab-portal-url-and-ap22-checklist.md"
    t07_t08_runbook_path = REPO_ROOT / "docs" / "ap22-t07-t08-execution-runbook.md"
    files = [
        REPO_ROOT / "scripts" / "gen_lab_tls_cert.sh",
        REPO_ROOT / "scripts" / "gen_lab_local_ca.sh",
        REPO_ROOT / "scripts" / "verify_portal_url.sh",
        REPO_ROOT / "scripts" / "verify_branch_a_radius.sh",
        runbook_path,
        t07_t08_runbook_path,
    ]

    mac_pattern = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert "BEGIN PRIVATE KEY" not in text
        assert "BEGIN RSA PRIVATE KEY" not in text
        assert "BEGIN EC PRIVATE KEY" not in text
        found_macs = {m.lower() for m in mac_pattern.findall(text)}
        unexpected_macs = found_macs - SYNTHETIC_TEST_MACS
        assert not unexpected_macs, f"Unexpected unredacted MACs in {path}: {unexpected_macs}"


def test_runbook_completeness_for_lab_and_ap22() -> None:
    runbook = (REPO_ROOT / "docs" / "lab-portal-url-and-ap22-checklist.md").read_text(
        encoding="utf-8"
    )
    for required in (
        "https://<portal-domain>/portal",
        "TBD / Pending Lab (Tham vấn Cố vấn Network nếu cần; Chủ dự án duyệt)",
        "3.4.2.0",
        "CNTGKPP0G4",
        "Allowed Domains",
        "Fail-Closed",
    ):
        assert required in runbook


def test_dockerfile_disables_uvicorn_raw_access_log() -> None:
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "uvicorn" in dockerfile_text
    assert "app.main:app" in dockerfile_text
    assert "--no-access-log" in dockerfile_text


def test_local_ca_script_and_cacert_e2e_readiness() -> None:
    ca_script = REPO_ROOT / "scripts" / "gen_lab_local_ca.sh"
    raw_ca = ca_script.read_bytes()
    assert b"\r\n" not in raw_ca, "gen_lab_local_ca.sh must use LF line endings"
    ca_text = raw_ca.decode("utf-8")
    assert ca_text.startswith("#!/usr/bin/env bash\n")
    assert "set -euo pipefail" in ca_text
    for token in ("extendedKeyUsage", "serverAuth", "chmod 600", "lab-root-ca.crt", "openssl verify"):
        assert token in ca_text

    verify_text = (REPO_ROOT / "scripts" / "verify_portal_url.sh").read_text(encoding="utf-8")
    for token in ("--cacert", "-verify_return_error", "/portal/decision", "decision=consent", "decision=decline"):
        assert token in verify_text

    gitignore_text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("nginx/certs/lab-ca/", "*.csr", "*.srl"):
        assert pattern in gitignore_text


def test_t07_t08_runbook_completeness_and_hygiene() -> None:
    runbook = (REPO_ROOT / "docs" / "ap22-t07-t08-execution-runbook.md").read_text(
        encoding="utf-8"
    )
    for required in (
        "CNTGKPP0G4",
        "3.4.2.0",
        "Private Network Mode",
        "CTIN-Lab-DemoA",
        "CTIN-Lab-DemoB",
        "https://<portal-domain>/portal/hpe_instant_on",
        "Allowed Domains",
        "Fail-Closed",
        "Rollback",
        "DevTools",
        "T09",
        "Bridged Adapter",
        "lab-root-ca.crt",
    ):
        assert required in runbook


def test_freeradius_branch_a_configs_sql_and_hygiene() -> None:
    entrypoint = REPO_ROOT / "freeradius" / "entrypoint.sh"
    raw_ep = entrypoint.read_bytes()
    assert b"\r\n" not in raw_ep, "freeradius/entrypoint.sh must use LF line endings"
    ep_text = raw_ep.decode("utf-8")
    assert ep_text.startswith("#!/bin/sh\n")
    assert "set -eu" in ep_text
    assert "CHANGE_ME" in ep_text
    assert "radiusd -C" in ep_text

    queries_text = (
        REPO_ROOT
        / "freeradius"
        / "raddb"
        / "mods-config"
        / "sql"
        / "main"
        / "postgresql"
        / "queries.conf.tmpl"
    ).read_text(encoding="utf-8")
    assert "status = 'GRANT_INITIATED'" in queries_text
    assert "120 seconds" in queries_text
    assert "Session-Timeout" in queries_text
    assert "[REDACTED]" in queries_text

    sql_003 = (REPO_ROOT / "app" / "db" / "sql" / "003_radius_accounting.sql").read_text(
        encoding="utf-8"
    )
    assert "CREATE TABLE IF NOT EXISTS radacct" in sql_003
    assert "CREATE TABLE IF NOT EXISTS radpostauth" in sql_003
    assert "TIMESTAMPTZ" in sql_003

    sql_004 = (REPO_ROOT / "app" / "db" / "sql" / "004_seed_ap22_lab.sql").read_text(
        encoding="utf-8"
    )
    for expected in (
        "CTIN-SmartWiFi-Lab::CTIN-Lab-DemoA",
        "CTIN-SmartWiFi-Lab::CTIN-Lab-DemoB",
        "CTIN-SmartWiFi-Lab::Guest-Lab",
        "captive-2022.aio.cloudauth.net",
    ):
        assert expected in sql_004
    mac_pattern = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
    assert not mac_pattern.findall(sql_004)

    compose = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "003_radius_accounting.sql" in compose
    assert "004_seed_ap22_lab.sql" in compose
    pg_section = compose.split("  postgres:", 1)[1].split("  freeradius:", 1)[0]
    assert "ports:" not in pg_section

    clients_text = (
        REPO_ROOT / "freeradius" / "raddb" / "clients.conf.tmpl"
    ).read_text(encoding="utf-8")
    assert "__RADIUS_SHARED_SECRET__" in clients_text
    assert "__RADIUS_CLIENT_CIDR__" in clients_text
    localhost_block, ap22_block = clients_text.split("client ap22_lab", 1)
    assert "require_message_authenticator = yes" in localhost_block
    assert "require_message_authenticator = yes" in ap22_block


def test_branch_a_radius_verify_script_lf_and_checks() -> None:
    script_path = REPO_ROOT / "scripts" / "verify_branch_a_radius.sh"
    raw = script_path.read_bytes()
    assert b"\r\n" not in raw, "verify_branch_a_radius.sh must use LF line endings for Ubuntu"
    text = raw.decode("utf-8")
    assert text.startswith("#!/usr/bin/env bash\n")
    assert "set -euo pipefail" in text
    assert "--secret" not in text

    for expected in (
        "docker compose --profile radius",
        "radiusd -C",
        "radtest",
        "radclient",
        "Received Access-Accept",
        "Received Access-Reject",
        "Access-Accept",
        "Access-Reject",
        "Session-Timeout",
        "radacct",
        "radpostauth",
        "[REDACTED]",
        "CTIN-Lab-DemoA",
        "CTIN-Lab-DemoB",
        "captive-2022.aio.cloudauth.net",
    ):
        assert expected in text
