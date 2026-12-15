#!/usr/bin/env python3
"""UTC (+/-5s) log reconciliation (TC-D01/D02) and 5-step evidence redaction tool.

Correlates FastAPI/Nginx Portal logs (UTC) against HPE Instant On AP22 / Cloud Portal
or FreeRADIUS accounting logs (UTC or configurable local offset such as +07:00), pairs
RADIUS Start/Interim-Update/Stop events by Acct-Session-Id, and writes redacted JSONL
and summary reports safe for PoC evidence review.

Security invariants:
- Reads optional MAC_HASH_SECRET ONLY from environment (never CLI arguments).
- Never prints or writes raw client MACs, secrets, passwords, tokens, private keys,
  raw IPv4 addresses, or PII into output artifacts.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

MAC_RE = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)")
PRIVATE_KEY_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
)
BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
INLINE_SECRET_RE = re.compile(
    r"\b(password|passwd|secret|token|api_key|apikey|shared_secret)\s*=\s*([^\s,;\"']+)",
    re.IGNORECASE,
)

SENSITIVE_KEY_MARKERS = (
    "secret",
    "password",
    "passwd",
    "token",
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "credential",
    "private_key",
)


def parse_tz_offset(offset_str: str) -> timezone:
    """Parse timezone offset strings like 'UTC', 'Z', '+07:00', '+0700', '-05:00'."""
    cleaned = (offset_str or "").strip().upper()
    if not cleaned or cleaned in {"UTC", "Z", "+00:00", "+0000", "0"}:
        return timezone.utc
    match = re.fullmatch(r"([+-])(\d{2}):?(\d{2})", cleaned)
    if not match:
        raise ValueError(f"Invalid timezone offset format: {offset_str!r}")
    sign = 1 if match.group(1) == "+" else -1
    hours = int(match.group(2))
    minutes = int(match.group(3))
    if hours > 23 or minutes > 59:
        raise ValueError(f"Timezone offset out of range: {offset_str!r}")
    return timezone(sign * timedelta(hours=hours, minutes=minutes))


def parse_timestamp_utc(value: Any, default_tz: timezone = timezone.utc) -> datetime | None:
    """Parse ISO-8601 or common log timestamps and normalize to UTC."""
    if value is None:
        return None
    if isinstance(value, datetime):
        dt = value if value.tzinfo is not None else value.replace(tzinfo=default_tz)
        return dt.astimezone(timezone.utc)

    raw = str(value).strip()
    if not raw:
        return None

    normalized = raw
    if normalized.endswith(("Z", "z")):
        normalized = normalized[:-1] + "+00:00"
    elif normalized.upper().endswith(" UTC"):
        normalized = normalized[:-4].strip() + "+00:00"
    elif normalized.upper().endswith(" GMT"):
        normalized = normalized[:-4].strip() + "+00:00"

    try:
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=default_tz)
        return dt.astimezone(timezone.utc)
    except ValueError:
        pass

    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S"):
        try:
            dt = datetime.strptime(raw, fmt).replace(tzinfo=default_tz)
            return dt.astimezone(timezone.utc)
        except ValueError:
            continue
    return None


def compute_hmac_mac(raw_mac: str, secret: str) -> str:
    """Compute HMAC-SHA256 matching app.logging_config.hash_client_mac."""
    normalized = raw_mac.strip().lower().replace("-", ":")
    digest = hmac.new(
        secret.encode("utf-8"),
        normalized.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"sha256:{digest}"


def normalize_mac(raw_mac: str | None) -> str | None:
    """Normalize MAC string to lowercase colon-separated form if valid."""
    if not raw_mac:
        return None
    match = MAC_RE.search(str(raw_mac))
    if not match:
        return None
    return match.group(0).replace("-", ":").lower()


def _canonical_key(key: str) -> str:
    return re.sub(r"[^a-z0-9]", "", key.strip().lower())


def _lookup_field(record: dict[str, Any], *aliases: str) -> str | None:
    canon_map = {_canonical_key(k): v for k, v in record.items()}
    for alias in aliases:
        val = canon_map.get(_canonical_key(alias))
        if val is not None and str(val).strip() != "":
            return str(val).strip()
    return None


@dataclass(frozen=True)
class NormalizedRecord:
    """Normalized log entry used internally for reconciliation before redaction."""

    source: str
    index: int
    raw: dict[str, Any]
    ts_utc: datetime | None
    event_type: str | None
    correlation_key: str | None
    session_id: str | None
    acct_session_id: str | None
    acct_status_type: str | None
    client_mac: str | None
    client_mac_hash: str | None
    ap_mac: str | None


def _normalize_record(
    raw: dict[str, Any],
    *,
    source: str,
    index: int,
    default_tz: timezone,
) -> NormalizedRecord:
    acct_status = _lookup_field(raw, "acct_status_type", "acctstatustype", "status_type")
    if acct_status and acct_status.lower() == "stop":
        ts_raw = _lookup_field(
            raw,
            "timestamp_utc",
            "acctstoptime",
            "timestamp",
            "time",
            "event_time",
            "created_at",
        )
    elif acct_status and acct_status.lower() == "start":
        ts_raw = _lookup_field(
            raw,
            "timestamp_utc",
            "acctstarttime",
            "timestamp",
            "time",
            "event_time",
            "created_at",
        )
    else:
        ts_raw = _lookup_field(
            raw,
            "timestamp_utc",
            "timestamp",
            "time",
            "event_time",
            "created_at",
            "acctupdatetime",
            "acctstarttime",
            "acctstoptime",
        )

    return NormalizedRecord(
        source=source,
        index=index,
        raw=raw,
        ts_utc=parse_timestamp_utc(ts_raw, default_tz=default_tz),
        event_type=_lookup_field(raw, "event_type", "event", "action"),
        correlation_key=_lookup_field(
            raw, "correlation_key", "vendor_session_ref", "session_ref"
        ),
        session_id=_lookup_field(raw, "session_id"),
        acct_session_id=_lookup_field(raw, "acct_session_id", "acctsessionid"),
        acct_status_type=acct_status,
        client_mac=normalize_mac(
            _lookup_field(raw, "client_mac", "callingstationid", "sta_mac", "mac")
        ),
        client_mac_hash=_lookup_field(raw, "client_mac_hash"),
        ap_mac=normalize_mac(_lookup_field(raw, "ap_mac", "calledstationid")),
    )


def _load_json_or_jsonl(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8-sig")
    stripped = text.strip()
    if not stripped:
        return []
    if stripped.startswith("["):
        data = json.loads(stripped)
        return [item for item in data if isinstance(item, dict)]

    records: list[dict[str, Any]] = []
    for line in text.splitlines():
        line_stripped = line.strip()
        if not line_stripped:
            continue
        brace_idx = line_stripped.find("{")
        if brace_idx == -1:
            continue
        try:
            obj = json.loads(line_stripped[brace_idx:])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            records.append(obj)
    return records


def load_portal_records(path: Path) -> list[NormalizedRecord]:
    """Load Portal JSON/JSONL or docker-compose stdout logs (assumed UTC)."""
    raw_items = _load_json_or_jsonl(path)
    return [
        _normalize_record(item, source="portal", index=idx, default_tz=timezone.utc)
        for idx, item in enumerate(raw_items, start=1)
    ]


def load_network_records(
    path: Path, default_tz: timezone = timezone.utc
) -> list[NormalizedRecord]:
    """Load AP22/Cloud Portal/FreeRADIUS logs from CSV, JSON, or JSONL."""
    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            raw_items = [dict(row) for row in reader]
    else:
        raw_items = _load_json_or_jsonl(path)

    return [
        _normalize_record(item, source="network", index=idx, default_tz=default_tz)
        for idx, item in enumerate(raw_items, start=1)
    ]


class ConsistentRedactor:
    """Applies 5-step redaction consistently across Portal and Network log artifacts."""

    def __init__(self) -> None:
        self._mac_map: dict[str, str] = {}
        self._ip_map: dict[str, str] = {}

    def _alias_mac(self, raw_mac: str) -> str:
        norm = raw_mac.replace("-", ":").lower()
        if norm not in self._mac_map:
            self._mac_map[norm] = f"MAC_REDACTED_{len(self._mac_map) + 1:02d}"
        return self._mac_map[norm]

    def _alias_ip(self, raw_ip: str) -> str:
        if raw_ip not in self._ip_map:
            self._ip_map[raw_ip] = f"IP_REDACTED_{len(self._ip_map) + 1:02d}"
        return self._ip_map[raw_ip]

    def redact_text(self, text: str) -> str:
        """Redact secrets, private keys, MACs, IPv4s, emails, and VN phones in text."""
        result = PRIVATE_KEY_RE.sub("[REDACTED_PRIVATE_KEY]", text)
        result = BEARER_RE.sub("Bearer [REDACTED]", result)
        result = INLINE_SECRET_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", result)
        result = MAC_RE.sub(lambda m: self._alias_mac(m.group(0)), result)
        result = IPV4_RE.sub(lambda m: self._alias_ip(m.group(0)), result)
        result = EMAIL_RE.sub("[REDACTED_EMAIL]", result)
        result = VN_PHONE_RE.sub("[REDACTED_PHONE]", result)
        return result

    def redact_value(self, value: Any, *, key: str | None = None) -> Any:
        """Recursively redact values while honoring sensitive key names."""
        if key is not None:
            lower_key = key.lower()
            if any(marker in lower_key for marker in SENSITIVE_KEY_MARKERS):
                return "[REDACTED]"

        if isinstance(value, dict):
            return {
                str(k): self.redact_value(v, key=str(k)) for k, v in value.items()
            }
        if isinstance(value, list):
            return [self.redact_value(item) for item in value]
        if isinstance(value, str):
            return self.redact_text(value)
        return value


def assert_clean_redacted_text(text: str) -> None:
    """Fail-closed check ensuring no raw MAC or private key header leaks into outputs."""
    if MAC_RE.search(text):
        raise ValueError("Redaction check failed: raw MAC pattern detected in output.")
    if "PRIVATE KEY-----" in text:
        raise ValueError("Redaction check failed: private key block detected in output.")


@dataclass(frozen=True)
class ReconciliationMatch:
    portal_index: int
    portal_timestamp_utc: str | None
    portal_event: str | None
    correlation_key: str | None
    session_id: str | None
    status: str  # MATCHED | OUT_OF_WINDOW | UNMATCHED | MISSING_TIMESTAMP
    match_basis: str | None
    network_index: int | None
    network_timestamp_utc: str | None
    delta_seconds: float | None


@dataclass(frozen=True)
class RadiusSessionSummary:
    acct_session_id: str
    has_start: bool
    interim_update_count: int
    has_stop: bool
    start_utc: str | None
    stop_utc: str | None
    status: str  # COMPLETE_START_STOP | INCOMPLETE


def _candidate_match_basis(
    portal_rec: NormalizedRecord,
    net_rec: NormalizedRecord,
    mac_hash_secret: str | None,
) -> tuple[int, str] | None:
    portal_ids = {
        v
        for v in (portal_rec.correlation_key, portal_rec.session_id, portal_rec.acct_session_id)
        if v
    }
    net_ids = {
        v
        for v in (net_rec.correlation_key, net_rec.session_id, net_rec.acct_session_id)
        if v
    }
    if portal_ids and net_ids and (portal_ids & net_ids):
        return (1, "correlation_or_session_id")

    if portal_rec.client_mac_hash:
        if net_rec.client_mac_hash and net_rec.client_mac_hash == portal_rec.client_mac_hash:
            return (2, "client_mac_hash")
        if mac_hash_secret and net_rec.client_mac:
            computed = compute_hmac_mac(net_rec.client_mac, mac_hash_secret)
            if hmac.compare_digest(computed, portal_rec.client_mac_hash):
                return (2, "hmac_client_mac_hash")

    if portal_rec.client_mac and net_rec.client_mac and portal_rec.client_mac == net_rec.client_mac:
        return (3, "normalized_client_mac")

    return None


def reconcile_records(
    portal_records: list[NormalizedRecord],
    network_records: list[NormalizedRecord],
    *,
    window_seconds: float = 5.0,
    mac_hash_secret: str | None = None,
) -> list[ReconciliationMatch]:
    """Match each Portal record against Network/RADIUS records within +/-window_seconds."""
    matches: list[ReconciliationMatch] = []
    for p_rec in portal_records:
        if p_rec.ts_utc is None:
            matches.append(
                ReconciliationMatch(
                    portal_index=p_rec.index,
                    portal_timestamp_utc=None,
                    portal_event=p_rec.event_type,
                    correlation_key=p_rec.correlation_key,
                    session_id=p_rec.session_id,
                    status="MISSING_TIMESTAMP",
                    match_basis=None,
                    network_index=None,
                    network_timestamp_utc=None,
                    delta_seconds=None,
                )
            )
            continue

        best: tuple[int, float, str, NormalizedRecord] | None = None
        for n_rec in network_records:
            if n_rec.ts_utc is None:
                continue
            basis = _candidate_match_basis(p_rec, n_rec, mac_hash_secret)
            if basis is None:
                continue
            priority, basis_label = basis
            delta = abs((n_rec.ts_utc - p_rec.ts_utc).total_seconds())
            if best is None or (priority, delta) < (best[0], best[1]):
                best = (priority, delta, basis_label, n_rec)

        if best is None:
            matches.append(
                ReconciliationMatch(
                    portal_index=p_rec.index,
                    portal_timestamp_utc=p_rec.ts_utc.isoformat().replace("+00:00", "Z"),
                    portal_event=p_rec.event_type,
                    correlation_key=p_rec.correlation_key,
                    session_id=p_rec.session_id,
                    status="UNMATCHED",
                    match_basis=None,
                    network_index=None,
                    network_timestamp_utc=None,
                    delta_seconds=None,
                )
            )
            continue

        _, delta, basis_label, matched_net = best
        status = "MATCHED" if delta <= window_seconds else "OUT_OF_WINDOW"
        assert matched_net.ts_utc is not None
        matches.append(
            ReconciliationMatch(
                portal_index=p_rec.index,
                portal_timestamp_utc=p_rec.ts_utc.isoformat().replace("+00:00", "Z"),
                portal_event=p_rec.event_type,
                correlation_key=p_rec.correlation_key,
                session_id=p_rec.session_id,
                status=status,
                match_basis=basis_label,
                network_index=matched_net.index,
                network_timestamp_utc=matched_net.ts_utc.isoformat().replace("+00:00", "Z"),
                delta_seconds=round(delta, 3),
            )
        )
    return matches


def summarize_radius_accounting(
    network_records: list[NormalizedRecord],
) -> list[RadiusSessionSummary]:
    """Group RADIUS accounting records by Acct-Session-Id to verify Start/Stop pairing."""
    grouped: dict[str, list[NormalizedRecord]] = {}
    for rec in network_records:
        if rec.acct_session_id:
            grouped.setdefault(rec.acct_session_id, []).append(rec)

    summaries: list[RadiusSessionSummary] = []
    for acct_id, recs in sorted(grouped.items()):
        starts: list[datetime] = []
        stops: list[datetime] = []
        has_start = False
        has_stop = False
        interim_count = 0

        for rec in recs:
            st = (rec.acct_status_type or "").strip().lower()
            if st == "start":
                has_start = True
                if rec.ts_utc:
                    starts.append(rec.ts_utc)
            elif st in {"interim-update", "interim", "alive"}:
                interim_count += 1
            elif st == "stop":
                has_stop = True
                if rec.ts_utc:
                    stops.append(rec.ts_utc)

        start_iso = min(starts).isoformat().replace("+00:00", "Z") if starts else None
        stop_iso = max(stops).isoformat().replace("+00:00", "Z") if stops else None
        summaries.append(
            RadiusSessionSummary(
                acct_session_id=acct_id,
                has_start=has_start,
                interim_update_count=interim_count,
                has_stop=has_stop,
                start_utc=start_iso,
                stop_utc=stop_iso,
                status="COMPLETE_START_STOP" if (has_start and has_stop) else "INCOMPLETE",
            )
        )
    return summaries


def _render_markdown_report(
    *,
    window_seconds: float,
    matches: list[ReconciliationMatch],
    radius_sessions: list[RadiusSessionSummary],
) -> str:
    matched_count = sum(1 for m in matches if m.status == "MATCHED")
    out_of_window_count = sum(1 for m in matches if m.status == "OUT_OF_WINDOW")
    unmatched_count = sum(1 for m in matches if m.status == "UNMATCHED")

    lines = [
        "# Báo Cáo Đối Chiếu Log UTC & Redaction (TC-D01 / TC-D02)",
        "",
        f"- **Ngưỡng đối chiếu:** `UTC ±{window_seconds:g}s`",
        f"- **Tổng bản ghi Portal:** `{len(matches)}` · **MATCHED:** `{matched_count}` · **OUT_OF_WINDOW:** `{out_of_window_count}` · **UNMATCHED:** `{unmatched_count}`",
        "",
        "## 1. Chi tiết đối chiếu Portal <-> Network / AP22 (`TC-D01`)",
        "",
        "| # Portal | Timestamp UTC | Event | Correlation / Session | Trạng thái | Cơ sở khớp | # Network | Network UTC | Δt (s) |",
        "| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :--- | :---: |",
    ]
    for m in matches:
        corr = m.correlation_key or m.session_id or "—"
        delta_str = f"{m.delta_seconds:.3f}" if m.delta_seconds is not None else "—"
        lines.append(
            f"| {m.portal_index} | {m.portal_timestamp_utc or '—'} | {m.portal_event or '—'} | `{corr}` | **{m.status}** | {m.match_basis or '—'} | {m.network_index or '—'} | {m.network_timestamp_utc or '—'} | {delta_str} |"
        )

    lines.extend(["", "## 2. Kiểm tra cặp RADIUS Accounting `Start` / `Stop` (`TC-D02`)", ""])
    if not radius_sessions:
        lines.append("_Không có bản ghi chứa `Acct-Session-Id` trong tập log mạng đầu vào._")
    else:
        lines.extend(
            [
                "| `Acct-Session-Id` | `Start` | `Interim-Update` | `Stop` | Start UTC | Stop UTC | Kết luận |",
                "| :--- | :---: | :---: | :---: | :--- | :--- | :---: |",
            ]
        )
        for rs in radius_sessions:
            lines.append(
                f"| `{rs.acct_session_id}` | {'Yes' if rs.has_start else 'No'} | {rs.interim_update_count} | {'Yes' if rs.has_stop else 'No'} | {rs.start_utc or '—'} | {rs.stop_utc or '—'} | **{rs.status}** |"
            )

    lines.append("")
    return "\n".join(lines)


def run_reconciliation(
    *,
    portal_log: Path,
    network_log: Path,
    out_dir: Path,
    window_seconds: float = 5.0,
    network_tz_offset: str = "+00:00",
    mac_hash_secret: str | None = None,
) -> dict[str, Any]:
    """Execute UTC reconciliation and 5-step redaction, writing 4 evidence files."""
    net_tz = parse_tz_offset(network_tz_offset)
    portal_records = load_portal_records(portal_log)
    network_records = load_network_records(network_log, default_tz=net_tz)

    matches = reconcile_records(
        portal_records,
        network_records,
        window_seconds=window_seconds,
        mac_hash_secret=mac_hash_secret,
    )
    radius_sessions = summarize_radius_accounting(network_records)

    redactor = ConsistentRedactor()
    portal_redacted_lines = [
        json.dumps(redactor.redact_value(rec.raw), ensure_ascii=False)
        for rec in portal_records
    ]
    network_redacted_lines = [
        json.dumps(redactor.redact_value(rec.raw), ensure_ascii=False)
        for rec in network_records
    ]

    summary = {
        "window_seconds": window_seconds,
        "network_tz_offset": network_tz_offset,
        "portal_count": len(portal_records),
        "network_count": len(network_records),
        "matched_count": sum(1 for m in matches if m.status == "MATCHED"),
        "out_of_window_count": sum(1 for m in matches if m.status == "OUT_OF_WINDOW"),
        "unmatched_count": sum(1 for m in matches if m.status == "UNMATCHED"),
        "missing_timestamp_count": sum(
            1 for m in matches if m.status == "MISSING_TIMESTAMP"
        ),
        "radius_session_count": len(radius_sessions),
        "radius_incomplete_count": sum(
            1 for r in radius_sessions if r.status != "COMPLETE_START_STOP"
        ),
        "matches": [redactor.redact_value(asdict(m)) for m in matches],
        "radius_sessions": [redactor.redact_value(asdict(r)) for r in radius_sessions],
    }

    portal_text = "\n".join(portal_redacted_lines) + ("\n" if portal_redacted_lines else "")
    network_text = "\n".join(network_redacted_lines) + ("\n" if network_redacted_lines else "")
    report_json_text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    report_md_text = redactor.redact_text(
        _render_markdown_report(
            window_seconds=window_seconds,
            matches=matches,
            radius_sessions=radius_sessions,
        )
    )

    for output_text in (portal_text, network_text, report_json_text, report_md_text):
        assert_clean_redacted_text(output_text)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "portal_redacted.jsonl").write_text(portal_text, encoding="utf-8")
    (out_dir / "network_redacted.jsonl").write_text(network_text, encoding="utf-8")
    (out_dir / "reconciliation_report.json").write_text(report_json_text, encoding="utf-8")
    (out_dir / "reconciliation_report.md").write_text(report_md_text, encoding="utf-8")
    return summary


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Reconcile Portal UTC logs against AP22/FreeRADIUS logs (+/-5s) "
            "and apply 5-step evidence redaction."
        )
    )
    parser.add_argument("--portal-log", required=True, type=Path, help="Path to Portal JSON/JSONL/docker log")
    parser.add_argument("--network-log", required=True, type=Path, help="Path to AP22/RADIUS CSV/JSON/JSONL log")
    parser.add_argument("--out-dir", required=True, type=Path, help="Output directory for redacted evidence")
    parser.add_argument("--window-seconds", type=float, default=5.0, help="Reconciliation window in seconds (default: 5.0)")
    parser.add_argument(
        "--network-tz-offset",
        default="+00:00",
        help="Timezone offset for naive network timestamps (e.g. +07:00 for Cloud Portal local time)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any Portal entry is unmatched/out-of-window or any RADIUS session is incomplete",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    mac_hash_secret = os.environ.get("MAC_HASH_SECRET") or None
    summary = run_reconciliation(
        portal_log=args.portal_log,
        network_log=args.network_log,
        out_dir=args.out_dir,
        window_seconds=args.window_seconds,
        network_tz_offset=args.network_tz_offset,
        mac_hash_secret=mac_hash_secret,
    )
    print(
        f"[OK] Portal={summary['portal_count']} Matched={summary['matched_count']} "
        f"OutOfWindow={summary['out_of_window_count']} Unmatched={summary['unmatched_count']} "
        f"RadiusSessions={summary['radius_session_count']} "
        f"RadiusIncomplete={summary['radius_incomplete_count']}"
    )
    if args.strict and (
        summary["out_of_window_count"] > 0
        or summary["unmatched_count"] > 0
        or summary["missing_timestamp_count"] > 0
        or summary["radius_incomplete_count"] > 0
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
