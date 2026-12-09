"""Dev/test-only mock AP grant receiver (/mock-ap/grant)."""

from __future__ import annotations

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

router = APIRouter(tags=["mock-ap"])


@router.api_route("/mock-ap/grant", methods=["GET", "POST"])
def mock_ap_grant(
    session_token: str = Query(default=""),
    correlation_key: str = Query(default=""),
    ap_id: str = Query(default=""),
    sim_result: str = Query(default="ok"),
) -> JSONResponse:
    """Simulate AP grant outcomes (ok -> 200, deny -> 403, timeout -> 504) for local dev/test."""
    mode = sim_result.strip().lower()
    if mode == "deny":
        return JSONResponse(
            status_code=403,
            content={
                "status": "denied",
                "ap_id": ap_id,
                "correlation_key": correlation_key,
                "message": "Mock AP denied network grant (dev/test simulation).",
            },
        )
    if mode == "timeout":
        return JSONResponse(
            status_code=504,
            content={
                "status": "timeout",
                "ap_id": ap_id,
                "correlation_key": correlation_key,
                "message": "Mock AP timed out waiting for AAA/controller (dev/test simulation).",
            },
        )
    return JSONResponse(
        status_code=200,
        content={
            "status": "granted",
            "ap_id": ap_id,
            "correlation_key": correlation_key,
            "has_session_token": bool(session_token),
            "message": "Mock AP granted Internet access (dev/test only; not real AP22 gate).",
        },
    )
