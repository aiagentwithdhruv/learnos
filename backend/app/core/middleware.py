"""Middleware for CORS, request logging, and tenant context."""

from __future__ import annotations

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every request with structured fields."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-Id", str(uuid.uuid4()))
        request.state.request_id = request_id

        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start) * 1000, 2)

        logger.info(
            "request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
                "user_agent": request.headers.get("user-agent", ""),
                "organization_id": request.headers.get("X-Organization-Id", ""),
            },
        )

        response.headers["X-Request-Id"] = request_id
        return response


class TenantContextMiddleware(BaseHTTPMiddleware):
    """Extract organization_id from header and set in request state."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        org_id = request.headers.get("X-Organization-Id", "")
        request.state.organization_id = org_id
        return await call_next(request)


def setup_middleware(app: FastAPI) -> None:
    """Register all middleware on the FastAPI app."""
    settings = get_settings()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(TenantContextMiddleware)
