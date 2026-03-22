"""Lesson schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class LessonCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    type: Literal["video", "text", "pdf", "slides", "code", "interactive"]
    content_url: str | None = None
    content_text: str | None = None
    duration_minutes: int | None = None
    order_index: int = 0
    is_free_preview: bool = False


class LessonUpdateRequest(BaseModel):
    title: str | None = None
    type: Literal["video", "text", "pdf", "slides", "code", "interactive"] | None = None
    content_url: str | None = None
    content_text: str | None = None
    duration_minutes: int | None = None
    order_index: int | None = None
    is_free_preview: bool | None = None


class LessonResponse(BaseModel):
    id: UUID
    organization_id: UUID
    section_id: UUID
    course_id: UUID
    title: str
    type: str
    content_url: str | None = None
    content_text: str | None = None
    duration_minutes: int | None = None
    order_index: int
    is_free_preview: bool = False
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class LessonContentUploadRequest(BaseModel):
    content_type: Literal["markdown", "html", "url", "file"]
    content: str
    metadata: dict[str, Any] = {}


class ReorderRequest(BaseModel):
    ordered_ids: list[UUID]


class PresignedUrlRequest(BaseModel):
    filename: str
    content_type: str


class PresignedUrlResponse(BaseModel):
    upload_url: str
    key: str
    bucket: str
