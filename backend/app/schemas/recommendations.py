"""Recommendation schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    course_id: UUID
    score: float
    reason: str | None = None
    algorithm: str
    rank: int
    is_dismissed: bool = False
    computed_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class RecommendationFeedbackRequest(BaseModel):
    recommendation_id: UUID
    course_id: UUID
    feedback: Literal["thumbs_up", "thumbs_down", "skip", "enroll"]


class OnboardingPreferencesRequest(BaseModel):
    goals: list[str] = []
    interests: list[str] = []
    experience_level: str = "beginner"
    role_title: str | None = None
    daily_time_budget_minutes: int = 30
