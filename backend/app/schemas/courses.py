"""Course schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class CourseCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    thumbnail_url: str | None = None
    category: str | None = None
    tags: list[str] = []
    difficulty: Literal["beginner", "intermediate", "advanced", "expert"]
    estimated_hours: float | None = None
    prerequisites: list[UUID] = []


class CourseUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    thumbnail_url: str | None = None
    category: str | None = None
    tags: list[str] | None = None
    difficulty: Literal["beginner", "intermediate", "advanced", "expert"] | None = None
    estimated_hours: float | None = None
    prerequisites: list[UUID] | None = None


class CourseResponse(BaseModel):
    id: UUID
    organization_id: UUID
    instructor_id: UUID
    title: str
    slug: str
    description: str | None = None
    thumbnail_url: str | None = None
    category: str | None = None
    tags: list[str] = []
    difficulty: str
    status: str
    estimated_hours: float | None = None
    prerequisites: list[Any] = []
    version: int = 1
    rating_avg: float = 0.0
    rating_count: int = 0
    enrollment_count: int = 0
    published_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class CourseSectionCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    order_index: int = 0


class CourseSectionResponse(BaseModel):
    id: UUID
    organization_id: UUID
    course_id: UUID
    title: str
    description: str | None = None
    order_index: int
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class EnrollmentResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    course_id: UUID
    status: str
    progress_percentage: float = 0.0
    enrolled_at: datetime
    completed_at: datetime | None = None
    last_accessed_at: datetime | None = None

    model_config = {"from_attributes": True}


class CourseReviewRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = None


class CurriculumResponse(BaseModel):
    course: CourseResponse
    sections: list[dict[str, Any]] = []
