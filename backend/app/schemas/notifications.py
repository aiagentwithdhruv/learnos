"""Notification schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    type: str
    title: str
    message: str
    data: dict[str, Any] = {}
    is_read: bool = False
    read_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationPreferencesResponse(BaseModel):
    email_enabled: bool = True
    push_enabled: bool = False
    digest_mode: str = "instant"
    types: dict[str, bool] = {}


class NotificationPreferencesUpdateRequest(BaseModel):
    email_enabled: bool | None = None
    push_enabled: bool | None = None
    digest_mode: str | None = None
    types: dict[str, bool] | None = None


class SendNotificationRequest(BaseModel):
    user_ids: list[UUID]
    type: Literal["system", "achievement", "deadline", "recommendation", "instructor", "enrollment", "assessment"]
    title: str
    message: str
    data: dict[str, Any] = {}


class UnreadCountResponse(BaseModel):
    count: int
