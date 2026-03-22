"""Lesson routes — CRUD, content, ordering."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor
from app.schemas.lessons import (
    LessonContentUploadRequest,
    LessonCreateRequest,
    LessonUpdateRequest,
    PresignedUrlRequest,
    ReorderRequest,
)
from app.services import lesson_service

router = APIRouter(tags=["Lessons"])


@router.get("/sections/{section_id}/lessons")
async def list_lessons(
    section_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """List lessons in a section."""
    lessons = await lesson_service.list_lessons(section_id, user.organization_id)
    return {"data": lessons, "message": "ok"}


@router.post("/sections/{section_id}/lessons")
async def create_lesson(
    section_id: str,
    body: LessonCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
    course_id: str = None,
):
    """Create a lesson in a section."""
    lesson = await lesson_service.create_lesson(
        section_id, course_id or "", body.model_dump(), user.organization_id
    )
    return {"data": lesson, "message": "ok"}


@router.get("/lessons/{lesson_id}")
async def get_lesson(
    lesson_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get lesson detail."""
    lesson = await lesson_service.get_lesson(lesson_id, user.organization_id)
    return {"data": lesson, "message": "ok"}


@router.patch("/lessons/{lesson_id}")
async def update_lesson(
    lesson_id: str,
    body: LessonUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Update a lesson."""
    data = body.model_dump(exclude_none=True)
    lesson = await lesson_service.update_lesson(lesson_id, data, user.organization_id)
    return {"data": lesson, "message": "ok"}


@router.delete("/lessons/{lesson_id}")
async def delete_lesson(
    lesson_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Delete a lesson."""
    await lesson_service.delete_lesson(lesson_id, user.organization_id)
    return {"data": None, "message": "Lesson deleted"}


@router.post("/lessons/{lesson_id}/content")
async def upload_content(
    lesson_id: str,
    body: LessonContentUploadRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Upload or set lesson content (triggers ingestion)."""
    result = await lesson_service.upload_lesson_content(
        lesson_id, body.content_type, body.content, user.organization_id, body.metadata
    )
    return {"data": result, "message": "ok"}


@router.post("/lessons/reorder")
async def reorder_lessons(
    body: ReorderRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Reorder lessons within a section."""
    await lesson_service.reorder_lessons([str(i) for i in body.ordered_ids], user.organization_id)
    return {"data": None, "message": "Reordered"}


@router.post("/upload/presigned-url")
async def get_presigned_url(
    body: PresignedUrlRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get S3 presigned URL for direct upload."""
    result = await lesson_service.get_presigned_url(body.filename, body.content_type)
    return {"data": result, "message": "ok"}
