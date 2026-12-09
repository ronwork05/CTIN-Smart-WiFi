"""Structured UTC JSON logging and HMAC-SHA256 MAC redaction helpers."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

FORBIDDEN_LOG_KEYS = frozenset(
    {
        "session_token",
        "password",
        "secret",
        "api_key",
        "token",
        "client_mac",
        "authorization",
        "radius_shared_secret",
        "mac_hash_secret",
    }
)


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format ending with 'Z'."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def hash_client_mac(raw_mac: str | None, secret: str) -> str | None:
    """Compute deterministic HMAC-SHA256 digest of client MAC; never returns raw MAC."""
    if not raw_mac:
        return None
    normalized = raw_mac.strip().lower()
    if not normalized:
        return None
    digest = hmac.new(
        secret.encode("utf-8"),
        normalized.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"sha256:{digest}"


def sanitize_log_extra(extra: dict[str, Any]) -> dict[str, Any]:
    """Redact sensitive keys from structured log payloads."""
    sanitized: dict[str, Any] = {}
    for key, value in extra.items():
        lower_key = key.lower()
        if lower_key in FORBIDDEN_LOG_KEYS or any(
            marker in lower_key for marker in ("secret", "password", "token", "api_key")
        ):
            sanitized[key] = "[REDACTED]"
        elif lower_key == "client_mac":
            sanitized[key] = "[REDACTED]"
        elif isinstance(value, dict):
            sanitized[key] = sanitize_log_extra(value)
        else:
            sanitized[key] = value
    return sanitized


class UtcJsonFormatter(logging.Formatter):
    """Formats log records as single-line UTC JSON objects."""

    _BUILTIN_ATTRS = frozenset(
        logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys()
    )

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp_utc": datetime.fromtimestamp(record.created, tz=timezone.utc)
            .isoformat()
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "event": getattr(record, "event", "log"),
            "message": record.getMessage(),
            "session_id": getattr(record, "session_id", None),
            "correlation_key": getattr(record, "correlation_key", None),
            "request_id": getattr(record, "request_id", None),
        }

        for optional_key in (
            "vendor",
            "project_code",
            "site_code",
            "ap_mac",
            "client_mac_hash",
            "error_code",
            "status_code",
        ):
            val = getattr(record, optional_key, None)
            if val is not None:
                payload[optional_key] = val

        extra_fields: dict[str, Any] = {}
        for key, value in record.__dict__.items():
            if key in self._BUILTIN_ATTRS or key in payload or key in {"message", "asctime"}:
                continue
            extra_fields[key] = value

        if extra_fields:
            payload.update(sanitize_log_extra(extra_fields))

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger to emit single-line UTC JSON to stdout."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(UtcJsonFormatter())
    root.handlers.clear()
    root.addHandler(handler)
