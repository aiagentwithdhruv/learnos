"""Video service — upload, streaming, engagement events."""

from __future__ import annotations

import logging
from typing import Any

from app.core.exceptions import NotFoundError
from app.integrations.s3_client import copy_to_content_bucket, generate_presigned_upload_url, get_cloudfront_url
from app.repositories.lesson_repo import LessonRepository
from app.repositories.video_repo import VideoEventRepository

logger = logging.getLogger(__name__)

lesson_repo = LessonRepository()
video_repo = VideoEventRepository()


async def initiate_upload(lesson_id: str, filename: str, content_type: str, org_id: str) -> dict:
    """Generate a presigned URL for video upload."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)

    result = await generate_presigned_upload_url(
        filename=filename,
        content_type=content_type,
        prefix=f"videos/{org_id}/{lesson_id}",
    )

    return {**result, "lesson_id": lesson_id}


async def confirm_upload(lesson_id: str, key: str, org_id: str) -> dict:
    """Confirm upload and move to content bucket."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)

    dest_key = f"content/{org_id}/videos/{lesson_id}/{key.split('/')[-1]}"
    s3_url = await copy_to_content_bucket(key, dest_key)

    # Update lesson with content URL
    cdn_url = get_cloudfront_url(dest_key)
    await lesson_repo.update(lesson_id, org_id, {
        "content_url": cdn_url,
        "type": "video",
    })

    return {"lesson_id": lesson_id, "content_url": cdn_url, "status": "confirmed"}


async def get_stream_url(lesson_id: str, org_id: str) -> dict:
    """Get a signed CloudFront URL for HLS streaming."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)

    content_url = lesson.get("content_url")
    if not content_url:
        raise NotFoundError("Video content not found for this lesson")

    return {
        "stream_url": content_url,
        "lesson_id": lesson_id,
        "duration_seconds": (lesson.get("duration_minutes") or 0) * 60,
    }


async def record_events(
    lesson_id: str, user_id: str, org_id: str, events: list[dict]
) -> dict:
    """Record video engagement events in batch."""
    records = []
    for event in events:
        records.append({
            "organization_id": org_id,
            "user_id": user_id,
            "lesson_id": lesson_id,
            "event_type": event["event_type"],
            "position_seconds": event["position_seconds"],
            "duration_seconds": event.get("duration_seconds"),
            "playback_speed": event.get("playback_speed", 1.0),
            "metadata": event.get("metadata", {}),
        })

    if records:
        await video_repo.create_batch(records)

    return {"recorded": len(records)}
