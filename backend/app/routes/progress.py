"""Progress tracking routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor, require_student
from app.schemas.progress import LessonProgressUpdateRequest
from app.services import progress_service

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("/courses")
async def get_course_progress(
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get progress for all enrolled courses."""
    progress = await progress_service.get_course_progress(user.user_id, user.organization_id)
    return {"data": progress, "message": "ok"}


@router.get("/courses/{course_id}")
async def get_course_detail_progress(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get detailed progress for a course."""
    progress = await progress_service.get_course_detail_progress(
        user.user_id, course_id, user.organization_id
    )
    return {"data": progress, "message": "ok"}


@router.post("/lessons/{lesson_id}")
async def update_lesson_progress(
    lesson_id: str,
    body: LessonProgressUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Update lesson progress."""
    result = await progress_service.update_lesson_progress(
        user.user_id, lesson_id, user.organization_id, body.model_dump(exclude_none=True)
    )
    return {"data": result, "message": "ok"}


@router.post("/lessons/{lesson_id}/complete")
async def mark_lesson_complete(
    lesson_id: str,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Mark a lesson as completed."""
    result = await progress_service.mark_lesson_complete(
        user.user_id, lesson_id, user.organization_id
    )
    return {"data": result, "message": "ok"}


@router.get("/streaks")
async def get_streaks(
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get current streak data."""
    streak = await progress_service.get_streaks(user.user_id, user.organization_id)
    return {"data": streak, "message": "ok"}


@router.get("/students/{student_id}")
async def get_student_progress(
    student_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get a student's progress (instructor view)."""
    progress = await progress_service.get_student_progress(student_id, user.organization_id)
    return {"data": progress, "message": "ok"}
