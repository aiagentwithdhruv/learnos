"""Certificate service."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from app.core.exceptions import NotFoundError
from app.repositories.certificate_repo import CertificateRepository

logger = logging.getLogger(__name__)

cert_repo = CertificateRepository()


async def generate_certificate(
    user_id: str,
    org_id: str,
    course_id: str | None = None,
    path_id: str | None = None,
) -> dict:
    """Generate a completion certificate."""
    verification_code = f"LOS-{uuid.uuid4().hex[:8].upper()}"
    title = "Course Completion Certificate"

    return await cert_repo.create({
        "organization_id": org_id,
        "user_id": user_id,
        "course_id": course_id,
        "path_id": path_id,
        "verification_code": verification_code,
        "title": title,
        "status": "issued",
        "issued_at": datetime.now(timezone.utc).isoformat(),
    })


async def list_certificates(user_id: str, org_id: str) -> list[dict]:
    """List certificates for a user."""
    return await cert_repo.list_by_user(user_id, org_id)


async def get_certificate(cert_id: str, org_id: str) -> dict:
    """Get a certificate by ID."""
    cert = await cert_repo.get_by_id(cert_id, org_id)
    if not cert:
        raise NotFoundError("Certificate", cert_id)
    return cert


async def verify_certificate(code: str) -> dict:
    """Verify a certificate by its public code."""
    cert = await cert_repo.get_by_verification_code(code)
    if not cert:
        return {"valid": False, "certificate": None}
    return {"valid": cert.get("status") == "issued", "certificate": cert}
