"""Notification service — in-app and email notifications."""

from __future__ import annotations

import logging
from typing import Any

from app.repositories.notification_repo import NotificationRepository

logger = logging.getLogger(__name__)

notification_repo = NotificationRepository()


async def list_notifications(user_id: str, org_id: str, limit: int = 20, offset: int = 0) -> tuple[list[dict], int]:
    """List notifications for a user."""
    return await notification_repo.list_by_user(user_id, org_id, limit, offset)


async def get_unread_count(user_id: str, org_id: str) -> int:
    """Get unread notification count."""
    return await notification_repo.count_unread(user_id, org_id)


async def mark_read(notification_id: str, org_id: str) -> None:
    """Mark a notification as read."""
    await notification_repo.mark_read(notification_id, org_id)


async def mark_all_read(user_id: str, org_id: str) -> None:
    """Mark all notifications as read."""
    await notification_repo.mark_all_read(user_id, org_id)


async def send_notification(
    org_id: str,
    user_ids: list[str],
    type: str,
    title: str,
    message: str,
    data: dict[str, Any] | None = None,
) -> list[dict]:
    """Send notifications to one or more users."""
    notifications = [
        {
            "organization_id": org_id,
            "user_id": uid,
            "type": type,
            "title": title,
            "message": message,
            "data": data or {},
        }
        for uid in user_ids
    ]
    return await notification_repo.create_batch(notifications)


async def get_preferences(user_id: str, org_id: str) -> dict:
    """Get notification preferences for a user."""
    from app.repositories.user_repo import UserRepository
    user_repo = UserRepository()
    user = await user_repo.get_by_id(user_id, org_id)
    metadata = (user or {}).get("metadata", {})
    return metadata.get("notification_preferences", {
        "email_enabled": True,
        "push_enabled": False,
        "digest_mode": "instant",
        "types": {},
    })


async def update_preferences(user_id: str, org_id: str, preferences: dict) -> dict:
    """Update notification preferences."""
    from app.repositories.user_repo import UserRepository
    user_repo = UserRepository()
    user = await user_repo.get_by_id(user_id, org_id)
    if not user:
        return {}
    metadata = user.get("metadata", {})
    metadata["notification_preferences"] = preferences
    await user_repo.update(user_id, org_id, {"metadata": metadata})
    return preferences
