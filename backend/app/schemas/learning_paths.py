"""Learning path schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class GeneratePathRequest(BaseModel):
    goals: list[str] = Field(min_length=1)
    experience_level: str = "beginner"
    role_title: str | None = None
    time_budget_minutes: int = 30
    preferred_style: str | None = None


class LearningPathCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    goal: str | None = None
    is_template: bool = False


class LearningPathUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    goal: str | None = None


class LearningPathNodeRequest(BaseModel):
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    assessment_id: UUID | None = None
    knowledge_node_id: UUID | None = None
    order_index: int = 0
    is_milestone: bool = False


class LearningPathNodeResponse(BaseModel):
    id: UUID
    organization_id: UUID
    path_id: UUID
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    assessment_id: UUID | None = None
    knowledge_node_id: UUID | None = None
    order_index: int
    is_milestone: bool = False
    status: str = "not_started"
    completed_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LearningPathResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID | None = None
    title: str
    description: str | None = None
    goal: str | None = None
    is_ai_generated: bool = False
    is_template: bool = False
    estimated_hours: float | None = None
    status: str = "not_started"
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None = None
    nodes: list[LearningPathNodeResponse] = []

    model_config = {"from_attributes": True}


class PathProgressResponse(BaseModel):
    path_id: UUID
    total_nodes: int
    completed_nodes: int
    progress_percentage: float
    current_node: LearningPathNodeResponse | None = None
    nodes: list[LearningPathNodeResponse] = []
