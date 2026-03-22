"""Shared Pydantic schemas: pagination, error response, base models."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Cursor-based pagination parameters."""
    cursor: str | None = None
    limit: int = Field(default=20, ge=1, le=100)


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list response."""
    data: list[T]
    total: int
    next_cursor: str | None = None
    message: str = "ok"


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response."""
    data: T
    message: str = "ok"


class ErrorDetail(BaseModel):
    """Individual field-level error."""
    field: str
    message: str


class ErrorBody(BaseModel):
    """Error response body."""
    code: str
    message: str
    details: list[ErrorDetail] | Any | None = None


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: ErrorBody


class BaseEntity(BaseModel):
    """Base model for all entities with id and timestamps."""
    id: UUID
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class OrgScopedEntity(BaseEntity):
    """Base model for organization-scoped entities."""
    organization_id: UUID


class MessageResponse(BaseModel):
    """Simple message response."""
    message: str
