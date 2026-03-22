"""AI Tutor schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ConversationCreateRequest(BaseModel):
    lesson_id: UUID | None = None
    course_id: UUID | None = None


class ConversationResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    title: str | None = None
    message_count: int = 0
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class TutorMessageResponse(BaseModel):
    id: UUID
    organization_id: UUID
    conversation_id: UUID
    sender_type: str
    content: str
    citations: list[dict[str, Any]] = []
    confidence: float | None = None
    tokens_used: int | None = None
    cost_usd: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TutorCompletionRequest(BaseModel):
    conversation_id: UUID
    lesson_id: UUID | None = None
    content: str = Field(min_length=1, max_length=4000)


class TutorCompletionResponse(BaseModel):
    message_id: UUID
    content: str
    citations: list[dict[str, Any]] = []
    confidence: float = 0.0


class TutorSuggestRequest(BaseModel):
    lesson_id: UUID
    topic: str | None = None


class TutorExplainRequest(BaseModel):
    concept: str
    difficulty_level: str = "beginner"


class WebSocketMessage(BaseModel):
    type: str  # "message"
    content: str
    lesson_id: UUID | None = None


class WebSocketToken(BaseModel):
    type: str = "token"
    content: str


class WebSocketComplete(BaseModel):
    type: str = "complete"
    message_id: UUID
    citations: list[dict[str, Any]] = []
    confidence: float = 0.0
