"""Video routes — upload, stream, engagement events."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor, require_student
from app.schemas.video import VideoConfirmRequest, VideoEventBatchRequest, VideoUploadRequest
from app.services import video_service

router = APIRouter(prefix="/video", tags=["Video"])


@router.post("/upload")
async def initiate_upload(
    body: VideoUploadRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get presigned URL for video upload."""
    result = await video_service.initiate_upload(
        str(body.lesson_id), body.filename, body.content_type, user.organization_id
    )
    return {"data": result, "message": "ok"}


@router.post("/{lesson_id}/confirm")
async def confirm_upload(
    lesson_id: str,
    body: VideoConfirmRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Confirm upload complete."""
    result = await video_service.confirm_upload(lesson_id, body.key, user.organization_id)
    return {"data": result, "message": "ok"}


@router.get("/{lesson_id}/stream")
async def get_stream(
    lesson_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get signed streaming URL."""
    result = await video_service.get_stream_url(lesson_id, user.organization_id)
    return {"data": result, "message": "ok"}


@router.post("/{lesson_id}/events")
async def record_events(
    lesson_id: str,
    body: VideoEventBatchRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Record video engagement events."""
    events = [e.model_dump() for e in body.events]
    result = await video_service.record_events(
        lesson_id, user.user_id, user.organization_id, events
    )
    return {"data": result, "message": "ok"}
