"""Notification routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor
from app.schemas.notifications import NotificationPreferencesUpdateRequest, SendNotificationRequest
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def list_notifications(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List notifications for current user."""
    notifications, total = await notification_service.list_notifications(
        user.user_id, user.organization_id, limit, offset
    )
    return {"data": notifications, "total": total, "message": "ok"}


@router.get("/unread-count")
async def unread_count(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get unread notification count."""
    count = await notification_service.get_unread_count(user.user_id, user.organization_id)
    return {"data": {"count": count}, "message": "ok"}


@router.patch("/{notification_id}/read")
async def mark_read(
    notification_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Mark notification as read."""
    await notification_service.mark_read(notification_id, user.organization_id)
    return {"data": None, "message": "ok"}


@router.post("/mark-all-read")
async def mark_all_read(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Mark all notifications as read."""
    await notification_service.mark_all_read(user.user_id, user.organization_id)
    return {"data": None, "message": "ok"}


@router.get("/preferences")
async def get_preferences(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get notification preferences."""
    prefs = await notification_service.get_preferences(user.user_id, user.organization_id)
    return {"data": prefs, "message": "ok"}


@router.patch("/preferences")
async def update_preferences(
    body: NotificationPreferencesUpdateRequest,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Update notification preferences."""
    prefs = await notification_service.update_preferences(
        user.user_id, user.organization_id, body.model_dump(exclude_none=True)
    )
    return {"data": prefs, "message": "ok"}


@router.post("/send")
async def send_notification(
    body: SendNotificationRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Send notification to users."""
    result = await notification_service.send_notification(
        user.organization_id,
        [str(uid) for uid in body.user_ids],
        body.type,
        body.title,
        body.message,
        body.data,
    )
    return {"data": result, "message": "ok"}
