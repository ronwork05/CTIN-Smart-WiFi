"""Vendor-agnostic Captive Portal HTTP routes (ZERO vendor branching)."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.services.portal_service import PortalService

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter(tags=["portal"])


def _build_portal_service(request: Request, db) -> PortalService:
    return PortalService(
        db=db,
        registry=request.app.state.adapter_registry,
        mac_hash_secret=request.app.state.settings.mac_hash_secret,
    )


def _wants_json(request: Request) -> bool:
    accept = request.headers.get("accept", "")
    return "application/json" in accept.lower()


def _no_store(response: Response) -> Response:
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return response


@router.get("/portal")
def portal_entry_default(request: Request) -> Response:
    """Handle captive portal entry using the configured default vendor adapter."""
    default_vendor: str = request.app.state.settings.default_vendor
    return _render_portal_entry(request=request, vendor_code=default_vendor)


@router.get("/portal/{vendor_code}")
def portal_entry_by_vendor(request: Request, vendor_code: str) -> Response:
    """Handle captive portal entry resolved polymorphically via AdapterRegistry."""
    return _render_portal_entry(request=request, vendor_code=vendor_code)


def _render_portal_entry(request: Request, vendor_code: str) -> Response:
    session_factory = request.app.state.session_factory
    request_id = getattr(request.state, "request_id", None)
    with session_factory() as db:
        service = _build_portal_service(request, db)
        entry_result = service.handle_entry(
            vendor_code=vendor_code,
            query_params=request.query_params,
            headers=request.headers,
            request_id=request_id,
        )

    if _wants_json(request):
        return _no_store(
            JSONResponse(
                status_code=200,
                content={
                    "session_id": str(entry_result.session_id),
                    "session_token": entry_result.session_token,
                    "vendor": entry_result.vendor,
                    "project_code": entry_result.project_code,
                    "site_code": entry_result.site_code,
                    "portal_title": entry_result.portal_title,
                    "site_name": entry_result.site_name,
                },
            )
        )

    return _no_store(
        templates.TemplateResponse(
            request=request,
            name="portal.html",
            context={"entry": entry_result},
            status_code=200,
        )
    )


@router.post("/portal/decision")
def portal_decision(
    request: Request,
    session_token: str = Form(""),
    decision: str = Form(""),
) -> Response:
    """Process one-time guest consent/decline decision via atomic state machine."""
    session_factory = request.app.state.session_factory
    request_id = getattr(request.state, "request_id", None)

    with session_factory() as db:
        service = _build_portal_service(request, db)
        result = service.handle_decision(
            session_token=session_token,
            decision=decision,
            request_id=request_id,
        )

    if result.outcome == "declined":
        if _wants_json(request):
            return _no_store(
                JSONResponse(
                    status_code=200,
                    content={
                        "status": "declined",
                        "session_id": str(result.session_id),
                        "message_code": (
                            result.decline_action.message_code
                            if result.decline_action
                            else "GUEST_DECLINED"
                        ),
                    },
                )
            )
        return _no_store(
            templates.TemplateResponse(
                request=request,
                name="declined.html",
                context={"result": result},
                status_code=200,
            )
        )

    grant_action = result.grant_action
    assert grant_action is not None

    if grant_action.action_type == "HTTP_REDIRECT" and grant_action.redirect_url:
        return _no_store(RedirectResponse(url=grant_action.redirect_url, status_code=302))

    if grant_action.action_type == "HTML_FORM_POST" and grant_action.form_action_url:
        return _no_store(
            templates.TemplateResponse(
                request=request,
                name="grant_form.html",
                context={"grant_action": grant_action},
                status_code=200,
            )
        )

    # RADIUS_AUTH or non-redirect grant action
    return _no_store(
        JSONResponse(
            status_code=200,
            content={
                "status": "grant_initiated",
                "action_type": grant_action.action_type,
                "session_id": str(result.session_id),
                "correlation_key": grant_action.correlation_key,
            },
        )
    )
