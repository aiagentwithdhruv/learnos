"""Lesson service — lesson management, content, ordering."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.exceptions import NotFoundError
from app.integrations.redis_client import enqueue
from app.integrations.s3_client import generate_presigned_upload_url
from app.repositories.lesson_repo import LessonContentRepository, LessonRepository

logger = logging.getLogger(__name__)

lesson_repo = LessonRepository()
content_repo = LessonContentRepository()


async def list_lessons(section_id: str, org_id: str) -> list[dict]:
    """List lessons in a section in order."""
    return await lesson_repo.list_by_section(section_id, org_id)


async def get_lesson(lesson_id: str, org_id: str) -> dict:
    """Get a lesson by ID."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)
    return lesson


async def create_lesson(section_id: str, course_id: str, data: dict, org_id: str) -> dict:
    """Create a lesson within a section."""
    order = data.get("order_index", await lesson_repo.get_next_order_index(section_id, org_id))
    return await lesson_repo.create({
        "organization_id": org_id,
        "section_id": section_id,
        "course_id": course_id,
        "title": data["title"],
        "type": data["type"],
        "content_url": data.get("content_url"),
        "content_text": data.get("content_text"),
        "duration_minutes": data.get("duration_minutes"),
        "order_index": order,
        "is_free_preview": data.get("is_free_preview", False),
    })


async def update_lesson(lesson_id: str, data: dict, org_id: str) -> dict:
    """Update a lesson."""
    clean = {k: v for k, v in data.items() if v is not None}
    clean["updated_at"] = datetime.now(timezone.utc).isoformat()
    updated = await lesson_repo.update(lesson_id, org_id, clean)
    if not updated:
        raise NotFoundError("Lesson", lesson_id)
    return updated


async def delete_lesson(lesson_id: str, org_id: str) -> None:
    """Delete a lesson and its content chunks."""
    await content_repo.delete_by_lesson(lesson_id, org_id)
    await lesson_repo.delete(lesson_id, org_id)


async def upload_lesson_content(lesson_id: str, content_type: str, content: str, org_id: str, metadata: dict = None) -> dict:
    """Set lesson content and trigger ingestion for RAG."""
    lesson = await get_lesson(lesson_id, org_id)

    # Update the lesson with content
    if content_type in ("markdown", "html"):
        await lesson_repo.update(lesson_id, org_id, {"content_text": content})
    elif content_type in ("url", "file"):
        await lesson_repo.update(lesson_id, org_id, {"content_url": content})

    # Trigger async ingestion
    await enqueue("ingestion", {
        "lesson_id": lesson_id,
        "course_id": lesson["course_id"],
        "organization_id": org_id,
        "content_type": content_type,
        "content": content,
        "metadata": metadata or {},
    })

    return {"message": "Content uploaded and ingestion queued", "lesson_id": lesson_id}


async def get_presigned_url(filename: str, content_type: str) -> dict:
    """Generate a presigned URL for direct S3 upload."""
    return await generate_presigned_upload_url(filename, content_type, prefix="lessons")


async def reorder_lessons(ordered_ids: list[str], org_id: str) -> None:
    """Reorder lessons by updating order_index for each."""
    for idx, lesson_id in enumerate(ordered_ids):
        await lesson_repo.update(str(lesson_id), org_id, {"order_index": idx})
