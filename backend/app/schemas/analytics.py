"""Analytics schemas."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel


class DashboardMetrics(BaseModel):
    active_learners: int = 0
    total_enrollments: int = 0
    avg_completion_rate: float = 0.0
    avg_engagement_score: float = 0.0
    courses_published: int = 0
    ai_tutor_conversations: int = 0
    at_risk_count: int = 0


class CourseAnalytics(BaseModel):
    course_id: UUID
    enrolled: int = 0
    started: int = 0
    completed: int = 0
    dropped: int = 0
    avg_score: float = 0.0
    avg_time_hours: float = 0.0
    completion_rate: float = 0.0
    lesson_metrics: list[dict[str, Any]] = []


class StudentAnalytics(BaseModel):
    user_id: UUID
    courses_enrolled: int = 0
    courses_completed: int = 0
    avg_score: float = 0.0
    total_time_hours: float = 0.0
    streak_days: int = 0
    tutor_messages: int = 0
    at_risk: bool = False


class OrgAnalytics(BaseModel):
    total_users: int = 0
    total_enrollments: int = 0
    avg_completion_rate: float = 0.0
    total_courses: int = 0
    ai_cost_usd: float = 0.0
    storage_gb: float = 0.0


class VideoAnalytics(BaseModel):
    lesson_id: UUID
    total_views: int = 0
    avg_watch_percentage: float = 0.0
    completion_rate: float = 0.0
    drop_off_points: list[dict[str, Any]] = []
    rewatch_segments: list[dict[str, Any]] = []


class AIUsageMetrics(BaseModel):
    total_conversations: int = 0
    total_messages: int = 0
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    avg_cost_per_learner: float = 0.0
    model_breakdown: list[dict[str, Any]] = []


class AtRiskLearner(BaseModel):
    user_id: UUID
    display_name: str
    email: str
    risk_score: float
    last_active: str | None = None
    courses_at_risk: list[dict[str, Any]] = []


class ExportRequest(BaseModel):
    type: str = "csv"
    date_range_start: str | None = None
    date_range_end: str | None = None
    filters: dict[str, Any] = {}
