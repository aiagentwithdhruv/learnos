"""Course service — course management, enrollment, publishing."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from app.core.exceptions import ConflictError, EnrollmentError, ForbiddenError, NotFoundError
from app.repositories.audit_repo import AuditLogRepository
from app.repositories.course_repo import CourseRepository, CourseSectionRepository
from app.repositories.enrollment_repo import EnrollmentRepository
from app.repositories.lesson_repo import LessonRepository
from app.repositories.progress_repo import ProgressRecordRepository

logger = logging.getLogger(__name__)

course_repo = CourseRepository()
section_repo = CourseSectionRepository()
lesson_repo = LessonRepository()
enrollment_repo = EnrollmentRepository()
progress_repo = ProgressRecordRepository()
audit_repo = AuditLogRepository()


async def list_courses(
    org_id: str,
    category: str | None = None,
    difficulty: str | None = None,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """List published courses with optional filters."""
    return await course_repo.list_published(org_id, category, difficulty, search, limit, offset)


async def get_course(course_id: str, org_id: str) -> dict:
    """Get course by ID."""
    course = await course_repo.get_by_id(course_id, org_id)
    if not course:
        raise NotFoundError("Course", course_id)
    return course


async def create_course(data: dict, instructor_id: str, org_id: str) -> dict:
    """Create a new course."""
    slug = await course_repo.generate_slug(org_id, data["title"])
    course_data = {
        **data,
        "organization_id": org_id,
        "instructor_id": instructor_id,
        "slug": slug,
        "status": "draft",
        "tags": data.get("tags", []),
        "prerequisites": data.get("prerequisites", []),
    }
    course = await course_repo.create(course_data)

    await audit_repo.log_action(
        org_id=org_id,
        actor_id=instructor_id,
        action="course.created",
        resource_type="course",
        resource_id=course.get("id"),
    )
    return course


async def update_course(course_id: str, data: dict, user_id: str, org_id: str, is_admin: bool = False) -> dict:
    """Update a course. Only owner or admin can update."""
    course = await get_course(course_id, org_id)
    if not is_admin and course.get("instructor_id") != user_id:
        raise ForbiddenError("Only the course owner or admin can update this course")

    clean_data = {k: v for k, v in data.items() if v is not None}
    clean_data["updated_at"] = datetime.now(timezone.utc).isoformat()

    updated = await course_repo.update(course_id, org_id, clean_data)
    if not updated:
        raise NotFoundError("Course", course_id)
    return updated


async def publish_course(course_id: str, user_id: str, org_id: str, is_admin: bool = False) -> dict:
    """Publish a course (draft -> published)."""
    course = await get_course(course_id, org_id)
    if not is_admin and course.get("instructor_id") != user_id:
        raise ForbiddenError("Only the course owner or admin can publish")

    if course.get("status") not in ("draft", "review"):
        raise ConflictError(f"Cannot publish course in '{course.get('status')}' status")

    now = datetime.now(timezone.utc).isoformat()
    updated = await course_repo.update(course_id, org_id, {
        "status": "published",
        "published_at": now,
        "updated_at": now,
    })

    await audit_repo.log_action(
        org_id=org_id,
        actor_id=user_id,
        action="course.published",
        resource_type="course",
        resource_id=course_id,
    )
    return updated


async def archive_course(course_id: str, user_id: str, org_id: str, is_admin: bool = False) -> dict:
    """Archive a course."""
    course = await get_course(course_id, org_id)
    if not is_admin and course.get("instructor_id") != user_id:
        raise ForbiddenError("Only the course owner or admin can archive")

    return await course_repo.update(course_id, org_id, {
        "status": "archived",
        "updated_at": datetime.now(timezone.utc).isoformat(),
    })


async def delete_course(course_id: str, user_id: str, org_id: str, is_admin: bool = False) -> None:
    """Soft delete a course."""
    course = await get_course(course_id, org_id)
    if not is_admin and course.get("instructor_id") != user_id:
        raise ForbiddenError("Only the course owner or admin can delete")
    await course_repo.soft_delete(course_id, org_id)


async def get_curriculum(course_id: str, org_id: str) -> dict:
    """Get the full curriculum: course + sections + lessons."""
    course = await get_course(course_id, org_id)
    sections = await section_repo.list_by_course(course_id, org_id)
    for section in sections:
        section["lessons"] = await lesson_repo.list_by_section(section["id"], org_id)
    return {"course": course, "sections": sections}


async def enroll(user_id: str, course_id: str, org_id: str) -> dict:
    """Enroll a student in a course."""
    course = await get_course(course_id, org_id)
    if course.get("status") != "published":
        raise EnrollmentError("Cannot enroll in an unpublished course")

    existing = await enrollment_repo.get_enrollment(user_id, course_id, org_id)
    if existing:
        raise ConflictError("Already enrolled in this course")

    enrollment = await enrollment_repo.create({
        "organization_id": org_id,
        "user_id": user_id,
        "course_id": course_id,
        "status": "active",
    })

    # Create progress record
    total_lessons = await lesson_repo.count_by_course(course_id, org_id)
    await progress_repo.upsert({
        "organization_id": org_id,
        "user_id": user_id,
        "course_id": course_id,
        "lessons_total": total_lessons,
        "status": "not_started",
    })

    await course_repo.increment_enrollment_count(course_id, org_id)

    await audit_repo.log_action(
        org_id=org_id,
        actor_id=user_id,
        action="user.enrolled",
        resource_type="course",
        resource_id=course_id,
    )
    return enrollment


async def unenroll(user_id: str, course_id: str, org_id: str) -> None:
    """Unenroll a student from a course."""
    existing = await enrollment_repo.get_enrollment(user_id, course_id, org_id)
    if not existing:
        raise NotFoundError("Enrollment")
    await enrollment_repo.update(existing["id"], org_id, {"status": "dropped"})


async def list_enrollments(
    course_id: str, org_id: str, limit: int = 20, offset: int = 0
) -> tuple[list[dict], int]:
    """List students enrolled in a course."""
    return await enrollment_repo.list_by_course(course_id, org_id, limit, offset)


# --- Sections ---

async def create_section(course_id: str, data: dict, user_id: str, org_id: str) -> dict:
    """Create a section within a course."""
    await get_course(course_id, org_id)  # validate course exists
    order = data.get("order_index", await section_repo.get_next_order_index(course_id, org_id))
    return await section_repo.create({
        "organization_id": org_id,
        "course_id": course_id,
        "title": data["title"],
        "description": data.get("description"),
        "order_index": order,
    })


async def update_section(section_id: str, data: dict, org_id: str) -> dict:
    """Update a section."""
    clean = {k: v for k, v in data.items() if v is not None}
    updated = await section_repo.update(section_id, org_id, clean)
    if not updated:
        raise NotFoundError("Section", section_id)
    return updated


async def delete_section(section_id: str, org_id: str) -> None:
    """Delete a section."""
    await section_repo.delete(section_id, org_id)
