"""Course routes — CRUD, publish, enroll, curriculum."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor, require_student
from app.schemas.courses import (
    CourseCreateRequest,
    CourseResponse,
    CourseReviewRequest,
    CourseSectionCreateRequest,
    CourseUpdateRequest,
)
from app.services import course_service

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.get("")
async def list_courses(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    category: str | None = None,
    difficulty: str | None = None,
    search: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List published courses with filters."""
    courses, total = await course_service.list_courses(
        user.organization_id, category, difficulty, search, limit, offset
    )
    return {"data": courses, "total": total, "message": "ok"}


@router.get("/{course_id}")
async def get_course(
    course_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get course detail."""
    course = await course_service.get_course(course_id, user.organization_id)
    return {"data": course, "message": "ok"}


@router.post("")
async def create_course(
    body: CourseCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create a new course."""
    data = body.model_dump()
    data["tags"] = data.get("tags", [])
    data["prerequisites"] = [str(p) for p in data.get("prerequisites", [])]
    course = await course_service.create_course(data, user.user_id, user.organization_id)
    return {"data": course, "message": "ok"}


@router.patch("/{course_id}")
async def update_course(
    course_id: str,
    body: CourseUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Update course metadata."""
    data = body.model_dump(exclude_none=True)
    if "prerequisites" in data:
        data["prerequisites"] = [str(p) for p in data["prerequisites"]]
    course = await course_service.update_course(
        course_id, data, user.user_id, user.organization_id, user.is_admin
    )
    return {"data": course, "message": "ok"}


@router.delete("/{course_id}")
async def delete_course(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Soft delete a course."""
    await course_service.delete_course(course_id, user.user_id, user.organization_id, user.is_admin)
    return {"data": None, "message": "Course deleted"}


@router.post("/{course_id}/publish")
async def publish_course(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Publish a course."""
    course = await course_service.publish_course(
        course_id, user.user_id, user.organization_id, user.is_admin
    )
    return {"data": course, "message": "ok"}


@router.post("/{course_id}/archive")
async def archive_course(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Archive a course."""
    course = await course_service.archive_course(
        course_id, user.user_id, user.organization_id, user.is_admin
    )
    return {"data": course, "message": "ok"}


@router.get("/{course_id}/curriculum")
async def get_curriculum(
    course_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get full curriculum (sections + lessons)."""
    result = await course_service.get_curriculum(course_id, user.organization_id)
    return {"data": result, "message": "ok"}


@router.post("/{course_id}/enroll")
async def enroll(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Enroll in a course."""
    enrollment = await course_service.enroll(user.user_id, course_id, user.organization_id)
    return {"data": enrollment, "message": "ok"}


@router.delete("/{course_id}/enroll")
async def unenroll(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Unenroll from a course."""
    await course_service.unenroll(user.user_id, course_id, user.organization_id)
    return {"data": None, "message": "Unenrolled"}


@router.get("/{course_id}/enrollments")
async def list_enrollments(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List students enrolled in a course."""
    enrollments, total = await course_service.list_enrollments(
        course_id, user.organization_id, limit, offset
    )
    return {"data": enrollments, "total": total, "message": "ok"}


# --- Sections ---

@router.get("/{course_id}/sections")
async def list_sections(
    course_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """List sections in a course."""
    from app.repositories.course_repo import CourseSectionRepository
    sections = await CourseSectionRepository().list_by_course(course_id, user.organization_id)
    return {"data": sections, "message": "ok"}


@router.post("/{course_id}/sections")
async def create_section(
    course_id: str,
    body: CourseSectionCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create a section in a course."""
    section = await course_service.create_section(
        course_id, body.model_dump(), user.user_id, user.organization_id
    )
    return {"data": section, "message": "ok"}
