"""Certificate schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CertificateGenerateRequest(BaseModel):
    course_id: UUID | None = None
    path_id: UUID | None = None


class CertificateResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    course_id: UUID | None = None
    path_id: UUID | None = None
    verification_code: str
    title: str
    status: str = "issued"
    pdf_url: str | None = None
    issued_at: datetime
    expires_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class CertificateVerifyResponse(BaseModel):
    valid: bool
    certificate: CertificateResponse | None = None
