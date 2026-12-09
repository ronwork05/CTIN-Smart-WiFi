"""Health & DB readiness endpoint (Fail-Closed 503 when DB is unreachable)."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz(request: Request) -> JSONResponse:
    """Verify database connectivity without exposing secrets."""
    session_factory = request.app.state.session_factory
    try:
        with session_factory() as db:
            db.execute(text("SELECT 1"))
        return JSONResponse(status_code=200, content={"status": "ok"})
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"status": "degraded"})
