"""Certificate routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_student
from app.schemas.certificates import CertificateGenerateRequest
from app.services import certificate_service

router = APIRouter(prefix="/certificates", tags=["Certificates"])


@router.post("/generate")
async def generate_certificate(
    body: CertificateGenerateRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Generate a completion certificate."""
    cert = await certificate_service.generate_certificate(
        user.user_id,
        user.organization_id,
        str(body.course_id) if body.course_id else None,
        str(body.path_id) if body.path_id else None,
    )
    return {"data": cert, "message": "ok"}


@router.get("")
async def list_certificates(
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """List user's certificates."""
    certs = await certificate_service.list_certificates(user.user_id, user.organization_id)
    return {"data": certs, "message": "ok"}


@router.get("/verify/{code}")
async def verify_certificate(code: str):
    """Public verification by code."""
    result = await certificate_service.verify_certificate(code)
    return {"data": result, "message": "ok"}


@router.get("/{cert_id}")
async def get_certificate(
    cert_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get certificate detail."""
    cert = await certificate_service.get_certificate(cert_id, user.organization_id)
    return {"data": cert, "message": "ok"}
