"""Tests for UTC (+/-5s) log reconciliation (TC-D01/D02) and 5-step evidence redaction."""

from __future__ import annotations

import json
from pathlib import Path

from app.logging_config import hash_client_mac
from scripts.reconcile_and_redact_logs import (
    load_network_records,
    load_portal_records,
    main as reconcile_cli_main,
    parse_tz_offset,
    reconcile_records,
    run_reconciliation,
    summarize_radius_accounting,
)


def test_reconcile_tc_d01_matches_within_5s_with_gmt7_conversion(tmp_path: Path) -> None:
    portal_log = tmp_path / "portal.log"
    portal_log.write_text(
        "\n".join(
            [
                'ctin-fastapi-portal  | {"timestamp_utc":"2026-12-15T04:00:10Z","event":"grant_initiated","session_id":"sess-01","correlation_key":"corr-01","ap_mac":"A8:BA:25:01:02:03"}',
                'ctin-fastapi-portal  | {"timestamp_utc":"2026-12-15T04:01:00Z","event":"decline","session_id":"sess-02","correlation_key":"corr-02"}',
            ]
        ),
        encoding="utf-8",
    )

    network_csv = tmp_path / "ap22_cloud.csv"
    network_csv.write_text(
        "\n".join(
            [
                "timestamp,correlation_key,client_mac,ap_mac,action",
                "2026-12-15 11:00:13,corr-01,02:00:00:00:00:01,A8:BA:25:01:02:03,allow",
                "2026-12-15 11:01:04,corr-02,02:00:00:00:00:01,A8:BA:25:01:02:03,deny",
            ]
        ),
        encoding="utf-8",
    )

    portal_recs = load_portal_records(portal_log)
    net_recs = load_network_records(network_csv, default_tz=parse_tz_offset("+07:00"))
    matches = reconcile_records(portal_recs, net_recs, window_seconds=5.0)

    assert len(matches) == 2
    assert matches[0].status == "MATCHED"
    assert matches[0].delta_seconds == 3.0
    assert matches[0].network_timestamp_utc == "2026-12-15T04:00:13Z"
    assert matches[1].status == "MATCHED"
    assert matches[1].delta_seconds == 4.0


def test_reconcile_flags_out_of_window_and_unmatched(tmp_path: Path) -> None:
    portal_log = tmp_path / "portal.jsonl"
    portal_log.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "timestamp_utc": "2026-12-15T04:00:00Z",
                        "event": "grant_initiated",
                        "correlation_key": "corr-late",
                    }
                ),
                json.dumps(
                    {
                        "timestamp_utc": "2026-12-15T04:05:00Z",
                        "event": "error",
                        "correlation_key": "corr-missing",
                    }
                ),
            ]
        ),
        encoding="utf-8",
    )
    network_log = tmp_path / "network.jsonl"
    network_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T04:00:08Z",
                "correlation_key": "corr-late",
            }
        ),
        encoding="utf-8",
    )

    matches = reconcile_records(
        load_portal_records(portal_log),
        load_network_records(network_log),
        window_seconds=5.0,
    )
    assert [m.status for m in matches] == ["OUT_OF_WINDOW", "UNMATCHED"]
    assert matches[0].delta_seconds == 8.0
    assert matches[1].delta_seconds is None


def test_reconcile_matches_hmac_client_mac_hash_without_leaking_raw_mac_or_secret(
    tmp_path: Path,
) -> None:
    synthetic_mac = "02:00:00:00:00:99"
    secret = "unit-test-hmac-secret-do-not-leak"
    mac_hash = hash_client_mac(synthetic_mac, secret)
    assert mac_hash is not None

    portal_log = tmp_path / "portal.jsonl"
    portal_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T05:00:00Z",
                "event": "impression",
                "session_id": "s-hmac-1",
                "client_mac_hash": mac_hash,
            }
        ),
        encoding="utf-8",
    )
    network_log = tmp_path / "network.jsonl"
    network_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T05:00:02Z",
                "Calling-Station-Id": "02-00-00-00-00-99",
            }
        ),
        encoding="utf-8",
    )

    out_dir = tmp_path / "evidence"
    summary = run_reconciliation(
        portal_log=portal_log,
        network_log=network_log,
        out_dir=out_dir,
        window_seconds=5.0,
        mac_hash_secret=secret,
    )
    assert summary["matched_count"] == 1
    assert summary["matches"][0]["match_basis"] == "hmac_client_mac_hash"

    for fname in (
        "portal_redacted.jsonl",
        "network_redacted.jsonl",
        "reconciliation_report.json",
        "reconciliation_report.md",
    ):
        content = (out_dir / fname).read_text(encoding="utf-8")
        assert synthetic_mac not in content.lower()
        assert "02-00-00-00-00-99" not in content
        assert secret not in content


def test_reconcile_tc_d02_radius_accounting_start_interim_stop_pairing(tmp_path: Path) -> None:
    rad_csv = tmp_path / "radacct.csv"
    rad_csv.write_text(
        "\n".join(
            [
                "Acct-Session-Id,Acct-Status-Type,timestamp_utc,Calling-Station-Id",
                "rad-sess-ok,Start,2026-12-15T06:00:00Z,02:00:00:00:00:11",
                "rad-sess-ok,Interim-Update,2026-12-15T06:05:00Z,02:00:00:00:00:11",
                "rad-sess-ok,Stop,2026-12-15T06:15:00Z,02:00:00:00:00:11",
                "rad-sess-open,Start,2026-12-15T06:20:00Z,02:00:00:00:00:22",
            ]
        ),
        encoding="utf-8",
    )

    sessions = {
        s.acct_session_id: s for s in summarize_radius_accounting(load_network_records(rad_csv))
    }
    assert sessions["rad-sess-ok"].status == "COMPLETE_START_STOP"
    assert sessions["rad-sess-ok"].has_start is True
    assert sessions["rad-sess-ok"].interim_update_count == 1
    assert sessions["rad-sess-ok"].has_stop is True
    assert sessions["rad-sess-ok"].start_utc == "2026-12-15T06:00:00Z"
    assert sessions["rad-sess-ok"].stop_utc == "2026-12-15T06:15:00Z"

    assert sessions["rad-sess-open"].status == "INCOMPLETE"
    assert sessions["rad-sess-open"].has_start is True
    assert sessions["rad-sess-open"].has_stop is False


def test_five_step_redaction_preserves_cross_file_correlation_and_strips_secrets_ips_macs_pii(
    tmp_path: Path,
) -> None:
    portal_log = tmp_path / "portal.jsonl"
    portal_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T07:00:00Z",
                "event": "grant_initiated",
                "correlation_key": "corr-redact",
                "session_token": "tok-super-secret",
                "radius_shared_secret": "rad-secret-123",
                "client_ip": "192.168.50.10",
                "ap_mac": "A8:BA:25:11:22:33",
                "debug_note": "Bearer abc.def.ghi email guest@example.com phone 0912345678",
                "pem": "-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQE\n-----END PRIVATE KEY-----",
            }
        ),
        encoding="utf-8",
    )
    network_log = tmp_path / "network.jsonl"
    network_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T07:00:01Z",
                "correlation_key": "corr-redact",
                "framed_ip": "192.168.50.10",
                "Called-Station-Id": "a8-ba-25-11-22-33",
                "client_mac": "02:00:00:00:00:77",
                "note": "password=dbpass123 contact +84987654321",
            }
        ),
        encoding="utf-8",
    )

    out_dir = tmp_path / "out"
    run_reconciliation(
        portal_log=portal_log,
        network_log=network_log,
        out_dir=out_dir,
    )

    portal_redacted = json.loads((out_dir / "portal_redacted.jsonl").read_text(encoding="utf-8"))
    network_redacted = json.loads((out_dir / "network_redacted.jsonl").read_text(encoding="utf-8"))

    assert portal_redacted["session_token"] == "[REDACTED]"
    assert portal_redacted["radius_shared_secret"] == "[REDACTED]"
    assert portal_redacted["client_ip"] == network_redacted["framed_ip"]
    assert portal_redacted["client_ip"].startswith("IP_REDACTED_")
    assert portal_redacted["ap_mac"] == network_redacted["Called-Station-Id"]
    assert portal_redacted["ap_mac"].startswith("MAC_REDACTED_")

    joined = (
        (out_dir / "portal_redacted.jsonl").read_text(encoding="utf-8")
        + (out_dir / "network_redacted.jsonl").read_text(encoding="utf-8")
        + (out_dir / "reconciliation_report.md").read_text(encoding="utf-8")
    )
    for forbidden in (
        "tok-super-secret",
        "rad-secret-123",
        "192.168.50.10",
        "A8:BA:25:11:22:33",
        "a8-ba-25-11-22-33",
        "02:00:00:00:00:77",
        "abc.def.ghi",
        "guest@example.com",
        "0912345678",
        "+84987654321",
        "dbpass123",
        "PRIVATE KEY",
    ):
        assert forbidden not in joined


def test_cli_end_to_end_generates_clean_evidence_pack(tmp_path: Path, monkeypatch) -> None:
    portal_log = tmp_path / "portal.jsonl"
    portal_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T08:00:00Z",
                "event": "grant_initiated",
                "correlation_key": "corr-cli",
            }
        ),
        encoding="utf-8",
    )
    network_log = tmp_path / "network.jsonl"
    network_log.write_text(
        json.dumps(
            {
                "timestamp_utc": "2026-12-15T08:00:02Z",
                "correlation_key": "corr-cli",
                "Acct-Session-Id": "acct-cli-1",
                "Acct-Status-Type": "Start",
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.delenv("MAC_HASH_SECRET", raising=False)
    out_dir = tmp_path / "cli_out"
    rc_ok = reconcile_cli_main(
        [
            "--portal-log",
            str(portal_log),
            "--network-log",
            str(network_log),
            "--out-dir",
            str(out_dir),
        ]
    )
    assert rc_ok == 0
    for name in (
        "portal_redacted.jsonl",
        "network_redacted.jsonl",
        "reconciliation_report.json",
        "reconciliation_report.md",
    ):
        assert (out_dir / name).is_file()

    # --strict must return 1 when RADIUS session is missing Stop
    rc_strict = reconcile_cli_main(
        [
            "--portal-log",
            str(portal_log),
            "--network-log",
            str(network_log),
            "--out-dir",
            str(out_dir),
            "--strict",
        ]
    )
    assert rc_strict == 1
