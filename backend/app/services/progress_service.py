"""Progress service — progress tracking, streaks, gamification."""

from __future__ import annotations

import logging
from datetime import date, datetime, timezone

from app.core.exceptions import NotFoundError
from app.repositories.enrollment_repo import EnrollmentRepository
from app.repositories.lesson_repo import LessonRepository
from app.repositories.progress_repo import LessonProgressRepository, ProgressRecordRepository, StreakRepository

logger = logging.getLogger(__name__)

progress_repo = ProgressRecordRepository()
lesson_progress_repo = LessonProgressRepository()
streak_repo = StreakRepository()
lesson_repo = LessonRepository()
enrollment_repo = EnrollmentRepository()


async def get_course_progress(user_id: str, org_id: str) -> list[dict]:
    """Get progress for all enrolled courses."""
    return await progress_repo.list_by_user(user_id, org_id)


async def get_course_detail_progress(user_id: str, course_id: str, org_id: str) -> dict:
    """Get detailed progress for a course including per-lesson."""
    record = await progress_repo.get_by_user_course(user_id, course_id, org_id)
    if not record:
        raise NotFoundError("Progress record not found")
    lessons = await lesson_progress_repo.list_by_user_course(user_id, course_id, org_id)
    return {**record, "lessons": lessons}


async def update_lesson_progress(
    user_id: str,
    lesson_id: str,
    org_id: str,
    data: dict,
) -> dict:
    """Update progress for a specific lesson."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)

    course_id = lesson["course_id"]

    existing = await lesson_progress_repo.get_by_user_lesson(user_id, lesson_id, org_id)

    update_data = {
        "organization_id": org_id,
        "user_id": user_id,
        "lesson_id": lesson_id,
        "course_id": course_id,
    }

    if data.get("status"):
        update_data["status"] = data["status"]
    if data.get("percentage_complete") is not None:
        update_data["percentage_complete"] = data["percentage_complete"]
    if data.get("time_spent_minutes") is not None:
        current_time = (existing or {}).get("time_spent_minutes", 0)
        update_data["time_spent_minutes"] = current_time + data["time_spent_minutes"]
    if data.get("last_position_seconds") is not None:
        update_data["last_position_seconds"] = data["last_position_seconds"]

    result = await lesson_progress_repo.upsert(update_data)

    # Update course-level progress
    await _recalculate_course_progress(user_id, course_id, org_id)

    # Update streak
    await _update_streak(user_id, org_id)

    return result


async def mark_lesson_complete(user_id: str, lesson_id: str, org_id: str) -> dict:
    """Mark a lesson as completed."""
    lesson = await lesson_repo.get_by_id(lesson_id, org_id)
    if not lesson:
        raise NotFoundError("Lesson", lesson_id)

    now = datetime.now(timezone.utc).isoformat()
    result = await lesson_progress_repo.upsert({
        "organization_id": org_id,
        "user_id": user_id,
        "lesson_id": lesson_id,
        "course_id": lesson["course_id"],
        "status": "completed",
        "percentage_complete": 100.0,
        "completed_at": now,
    })

    await _recalculate_course_progress(user_id, lesson["course_id"], org_id)
    await _update_streak(user_id, org_id)
    return result


async def get_streaks(user_id: str, org_id: str) -> dict:
    """Get streak data for a user."""
    streak = await streak_repo.get_by_user(user_id, org_id)
    if not streak:
        return {
            "user_id": user_id,
            "current_streak": 0,
            "longest_streak": 0,
            "last_activity_date": None,
            "streak_protected": False,
        }
    return streak


async def get_student_progress(student_id: str, org_id: str) -> dict:
    """Get a student's full progress (instructor view)."""
    courses = await progress_repo.list_by_user(student_id, org_id)
    streak = await get_streaks(student_id, org_id)
    return {
        "user_id": student_id,
        "courses": courses,
        "streak": streak,
    }


async def _recalculate_course_progress(user_id: str, course_id: str, org_id: str) -> None:
    """Recalculate course-level progress from lesson progress."""
    total_lessons = await lesson_repo.count_by_course(course_id, org_id)
    completed_lessons = await lesson_progress_repo.count_completed(user_id, course_id, org_id)

    if total_lessons == 0:
        return

    progress_pct = (completed_lessons / total_lessons) * 100
    status = "completed" if progress_pct >= 100 else ("in_progress" if progress_pct > 0 else "not_started")

    data = {
        "organization_id": org_id,
        "user_id": user_id,
        "course_id": course_id,
        "lessons_completed": completed_lessons,
        "lessons_total": total_lessons,
        "status": status,
    }
    if status == "completed":
        data["completed_at"] = datetime.now(timezone.utc).isoformat()

    await progress_repo.upsert(data)

    # Update enrollment progress too
    enrollments = await enrollment_repo.list_by_user(user_id, org_id)
    enrollment = next((e for e in enrollments if e["course_id"] == course_id), None)
    if enrollment:
        await enrollment_repo.update_progress(enrollment["id"], org_id, progress_pct)


async def _update_streak(user_id: str, org_id: str) -> None:
    """Update the user's learning streak."""
    today = date.today()
    streak = await streak_repo.get_by_user(user_id, org_id)

    if not streak:
        await streak_repo.upsert({
            "organization_id": org_id,
            "user_id": user_id,
            "current_streak": 1,
            "longest_streak": 1,
            "last_activity_date": today.isoformat(),
        })
        return

    last_activity = streak.get("last_activity_date")
    current = streak.get("current_streak", 0)
    longest = streak.get("longest_streak", 0)

    if last_activity:
        last_date = date.fromisoformat(str(last_activity))
        diff = (today - last_date).days

        if diff == 0:
            return  # Already active today
        elif diff == 1:
            current += 1
        elif diff == 2 and streak.get("streak_protected"):
            current += 1  # Streak protection used
        else:
            current = 1
    else:
        current = 1

    longest = max(longest, current)

    await streak_repo.upsert({
        "organization_id": org_id,
        "user_id": user_id,
        "current_streak": current,
        "longest_streak": longest,
        "last_activity_date": today.isoformat(),
        "streak_protected": False,
    })
