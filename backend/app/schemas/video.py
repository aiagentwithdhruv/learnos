"""Video schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel


class VideoUploadRequest(BaseModel):
    lesson_id: UUID
    filename: str
    content_type: str = "video/mp4"


class VideoUploadResponse(BaseModel):
    upload_url: str
    key: str
    bucket: str
    lesson_id: UUID


class VideoConfirmRequest(BaseModel):
    key: str


class VideoStreamResponse(BaseModel):
    stream_url: str
    lesson_id: UUID
    duration_seconds: int | None = None


class VideoEventRequest(BaseModel):
    event_type: Literal["play", "pause", "seek", "speed_change", "segment_watched", "buffer", "complete"]
    position_seconds: float
    duration_seconds: float | None = None
    playback_speed: float = 1.0
    metadata: dict[str, Any] = {}


class VideoEventBatchRequest(BaseModel):
    events: list[VideoEventRequest]


class BookmarkCreateRequest(BaseModel):
    position_seconds: float
    note: str | None = None


class BookmarkResponse(BaseModel):
    id: UUID
    lesson_id: UUID
    user_id: UUID
    position_seconds: float
    note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
