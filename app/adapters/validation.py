"""URL/host validation against Open Redirect and lightweight OS hint detection."""

from __future__ import annotations

from typing import Sequence
from urllib.parse import urlsplit

from app.adapters.base import ValidatedGrantTarget
from app.adapters.errors import InvalidGrantTargetError

_FORBIDDEN_URL_CHARS = ("\r", "\n", "\t", "\x00", "\\")


def validate_https_grant_target(
    raw_target: str | None,
    allowed_grant_hosts: Sequence[str],
) -> ValidatedGrantTarget:
    """Enforce HTTPS scheme and exact hostname membership in site's allowed_grant_hosts."""
    if not raw_target or not isinstance(raw_target, str):
        raise InvalidGrantTargetError(
            "missing_grant_target",
            "Grant target URL is missing.",
        )

    cleaned = raw_target.strip()
    if not cleaned or cleaned != raw_target:
        raise InvalidGrantTargetError(
            "invalid_grant_target",
            "Grant target URL must not be empty or contain leading/trailing whitespace.",
        )

    if any(ch in cleaned for ch in _FORBIDDEN_URL_CHARS):
        raise InvalidGrantTargetError(
            "invalid_grant_target_chars",
            "Grant target URL contains forbidden control or backslash characters.",
        )

    allowed_set = {
        host.strip().lower()
        for host in allowed_grant_hosts
        if isinstance(host, str) and host.strip()
    }
    if not allowed_set:
        raise InvalidGrantTargetError(
            "empty_grant_host_whitelist",
            "Site has no allowed_grant_hosts configured (Fail-Closed).",
        )

    parsed = urlsplit(cleaned)
    if parsed.scheme.lower() != "https":
        raise InvalidGrantTargetError(
            "insecure_grant_scheme",
            "Grant target URL must use https scheme.",
        )

    if parsed.username is not None or parsed.password is not None:
        raise InvalidGrantTargetError(
            "grant_userinfo_forbidden",
            "Grant target URL must not contain embedded credentials.",
        )

    if not parsed.netloc:
        raise InvalidGrantTargetError(
            "missing_grant_host",
            "Grant target URL is missing a valid host.",
        )

    hostname = (parsed.hostname or "").lower()
    if not hostname or hostname.endswith("."):
        raise InvalidGrantTargetError(
            "invalid_grant_host",
            "Grant target hostname is invalid.",
        )

    if hostname not in allowed_set:
        raise InvalidGrantTargetError(
            "unlisted_grant_host",
            "Grant target hostname is not in site allowed_grant_hosts.",
        )

    return ValidatedGrantTarget(target_url=cleaned, allowed_host=hostname)


def detect_os_family(user_agent: str | None) -> str:
    """Classify client OS family from User-Agent for PoC statistics only."""
    if not user_agent:
        return "Unknown"
    ua = user_agent.lower()
    if "iphone" in ua or "ipad" in ua or "ipod" in ua or "captivenetworksupport" in ua:
        return "iOS"
    if "android" in ua:
        return "Android"
    if "windows" in ua:
        return "Windows"
    if "mac os x" in ua or "macintosh" in ua:
        return "macOS"
    if "linux" in ua:
        return "Linux"
    return "Unknown"
