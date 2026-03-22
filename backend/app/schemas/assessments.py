"""Assessment schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class AssessmentCreateRequest(BaseModel):
    course_id: UUID
    section_id: UUID | None = None
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    type: Literal["quiz", "exam", "pre_assessment", "practice"]
    time_limit_minutes: int | None = None
    passing_score: float = 70.0
    max_attempts: int = 3
    randomize_questions: bool = True
    show_explanations: bool = True
    is_adaptive: bool = False


class AssessmentUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    time_limit_minutes: int | None = None
    passing_score: float | None = None
    max_attempts: int | None = None
    randomize_questions: bool | None = None
    show_explanations: bool | None = None


class AssessmentResponse(BaseModel):
    id: UUID
    organization_id: UUID
    course_id: UUID
    section_id: UUID | None = None
    title: str
    description: str | None = None
    type: str
    time_limit_minutes: int | None = None
    passing_score: float = 70.0
    max_attempts: int = 3
    randomize_questions: bool = True
    show_explanations: bool = True
    is_adaptive: bool = False
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class QuestionCreateRequest(BaseModel):
    type: Literal["mcq", "multi_select", "true_false", "short_answer", "coding", "essay"]
    content: str = Field(min_length=1)
    options: list[dict[str, Any]] | None = None
    correct_answer: Any
    explanation: str | None = None
    points: float = 1.0
    difficulty: Literal["beginner", "intermediate", "advanced", "expert"]
    grading_rubric: str | None = None
    knowledge_node_id: UUID | None = None
    order_index: int = 0


class QuestionResponse(BaseModel):
    id: UUID
    organization_id: UUID
    assessment_id: UUID
    type: str
    content: str
    options: list[dict[str, Any]] | None = None
    explanation: str | None = None
    points: float = 1.0
    difficulty: str
    knowledge_node_id: UUID | None = None
    order_index: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AnswerSubmission(BaseModel):
    question_id: UUID
    answer: Any


class AssessmentSubmitRequest(BaseModel):
    answers: list[AnswerSubmission]


class SubmissionResponse(BaseModel):
    id: UUID
    organization_id: UUID
    assessment_id: UUID
    user_id: UUID
    attempt_number: int
    score: float | None = None
    total_points: float | None = None
    earned_points: float | None = None
    passed: bool | None = None
    time_taken_minutes: float | None = None
    started_at: datetime
    submitted_at: datetime | None = None
    graded_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnswerResponse(BaseModel):
    id: UUID
    submission_id: UUID
    question_id: UUID
    answer: Any
    is_correct: bool | None = None
    points_earned: float = 0.0
    ai_feedback: str | None = None

    model_config = {"from_attributes": True}


class AssessmentAnalyticsResponse(BaseModel):
    assessment_id: UUID
    total_submissions: int
    avg_score: float
    pass_rate: float
    avg_time_minutes: float
    difficulty_index: float
    question_analytics: list[dict[str, Any]] = []
