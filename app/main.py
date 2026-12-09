"""FastAPI application factory for CTIN Smart WiFi V1.0 (PoC)."""

from __future__ import annotations

import logging
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from app.adapters.errors import AdapterError
from app.adapters.registry import AdapterRegistry, build_default_registry
from app.config import Settings, get_settings
from app.db.seed import seed_demo_data
from app.db.session import create_engine_from_url, create_session_factory, init_db_tables
from app.logging_config import configure_logging
from app.routers import health, mock_ap, portal

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
logger = logging.getLogger("ctin.portal.app")


def _wants_json(request: Request) -> bool:
    return "application/json" in request.headers.get("accept", "").lower()


def _fail_closed_response(
    request: Request,
    *,
    status_code: int,
    error_code: str,
    message: str,
) -> Response:
    if _wants_json(request):
        response: Response = JSONResponse(
            status_code=status_code,
            content={
                "status": "error",
                "error_code": error_code,
                "message": message,
            },
        )
    else:
        response = templates.TemplateResponse(
            request=request,
            name="error.html",
            context={
                "error_code": error_code,
                "message": message,
            },
            status_code=status_code,
        )
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return response


def create_app(
    settings: Settings | None = None,
    engine: Engine | None = None,
    adapter_registry: AdapterRegistry | None = None,
) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    resolved_settings.validate_security_settings()
    configure_logging(resolved_settings.log_level)

    resolved_engine = engine or create_engine_from_url(resolved_settings.database_url)
    session_factory = create_session_factory(resolved_engine)
    resolved_registry = adapter_registry or build_default_registry()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if resolved_settings.auto_init_db:
            try:
                init_db_tables(resolved_engine)
                if resolved_settings.auto_seed_demo_data:
                    with session_factory() as db:
                        seed_demo_data(db)
            except SQLAlchemyError:
                logger.error(
                    "Database unavailable during startup; portal will operate Fail-Closed (503)",
                    extra={"event": "startup_db_unavailable", "error_code": "db_unavailable"},
                )
        yield

    application = FastAPI(
        title="CTIN Smart WiFi V1.0 (PoC)",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.state.settings = resolved_settings
    application.state.engine = resolved_engine
    application.state.session_factory = session_factory
    application.state.adapter_registry = resolved_registry

    @application.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        request.state.request_id = req_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        return response

    @application.exception_handler(AdapterError)
    async def handle_adapter_error(request: Request, exc: AdapterError) -> Response:
        return _fail_closed_response(
            request,
            status_code=exc.http_status,
            error_code=exc.error_code,
            message=exc.message,
        )

    @application.exception_handler(SQLAlchemyError)
    async def handle_db_error(request: Request, _exc: SQLAlchemyError) -> Response:
        request_id = getattr(request.state, "request_id", None)
        logger.error(
            "Database error encountered (Fail-Closed 503)",
            extra={
                "event": "db_error",
                "error_code": "db_unavailable",
                "request_id": request_id,
            },
        )
        return _fail_closed_response(
            request,
            status_code=503,
            error_code="db_unavailable",
            message="Hệ thống đang tạm thời gián đoạn. Kết nối Internet vẫn được giữ chặn an toàn.",
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, _exc: Exception) -> Response:
        request_id = getattr(request.state, "request_id", None)
        logger.exception(
            "Unhandled server error (Fail-Closed 503)",
            extra={
                "event": "unexpected_error",
                "error_code": "internal_error",
                "request_id": request_id,
            },
        )
        return _fail_closed_response(
            request,
            status_code=503,
            error_code="internal_error",
            message="Hệ thống gặp lỗi xử lý nội bộ. Kết nối Internet vẫn được giữ chặn an toàn.",
        )

    application.include_router(health.router)
    application.include_router(portal.router)
    if resolved_settings.enable_mock_ap_endpoint:
        application.include_router(mock_ap.router)

    return application


app = create_app()
