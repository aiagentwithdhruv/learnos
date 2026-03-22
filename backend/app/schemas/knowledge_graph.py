"""Knowledge graph schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class KnowledgeNodeCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    type: Literal["concept", "skill", "topic", "prerequisite"]
    difficulty: Literal["beginner", "intermediate", "advanced", "expert"] | None = None
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    metadata: dict[str, Any] = {}


class KnowledgeNodeUpdateRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    type: Literal["concept", "skill", "topic", "prerequisite"] | None = None
    difficulty: Literal["beginner", "intermediate", "advanced", "expert"] | None = None
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    metadata: dict[str, Any] | None = None


class KnowledgeNodeResponse(BaseModel):
    id: UUID
    organization_id: UUID
    name: str
    description: str | None = None
    type: str
    difficulty: str | None = None
    course_id: UUID | None = None
    lesson_id: UUID | None = None
    metadata: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class KnowledgeEdgeCreateRequest(BaseModel):
    source_node_id: UUID
    target_node_id: UUID
    edge_type: Literal["prerequisite", "related", "builds_on"]
    weight: float = 1.0


class KnowledgeEdgeResponse(BaseModel):
    id: UUID
    organization_id: UUID
    source_node_id: UUID
    target_node_id: UUID
    edge_type: str
    weight: float = 1.0
    created_at: datetime

    model_config = {"from_attributes": True}


class GraphVisualizationResponse(BaseModel):
    nodes: list[KnowledgeNodeResponse] = []
    edges: list[KnowledgeEdgeResponse] = []


class KnowledgeGapResponse(BaseModel):
    student_id: UUID
    target_nodes: list[KnowledgeNodeResponse] = []
    gap_nodes: list[KnowledgeNodeResponse] = []
    mastery_levels: dict[str, float] = {}
