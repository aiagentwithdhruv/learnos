"""Progress tracking schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class LessonProgressUpdateRequest(BaseModel):
    status: str | None = None
    percentage_complete: float | None = Field(default=None, ge=0.0, le=100.0)
    time_spent_minutes: int | None = None
    last_position_seconds: int | None = None


class LessonProgressResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    lesson_id: UUID
    course_id: UUID
    status: str = "not_started"
    percentage_complete: float = 0.0
    time_spent_minutes: int = 0
    completed_at: datetime | None = None
    last_position_seconds: int = 0
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class CourseProgressResponse(BaseModel):
    course_id: UUID
    user_id: UUID
    lessons_completed: int = 0
    lessons_total: int = 0
    time_spent_minutes: int = 0
    status: str = "not_started"
    progress_percentage: float = 0.0
    last_lesson_id: UUID | None = None


class StreakResponse(BaseModel):
    user_id: UUID
    current_streak: int = 0
    longest_streak: int = 0
    last_activity_date: str | None = None
    streak_protected: bool = False


class MilestoneResponse(BaseModel):
    id: str
    title: str
    description: str
    achieved: bool = False
    achieved_at: datetime | None = None


class TimeSpentResponse(BaseModel):
    daily: list[dict] = []
    weekly: list[dict] = []
    monthly: list[dict] = []
    total_minutes: int = 0
