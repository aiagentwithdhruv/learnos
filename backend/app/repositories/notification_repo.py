"""Notification repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class NotificationRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("notifications")

    async def list_by_user(
        self, user_id: str, org_id: str, limit: int = 20, offset: int = 0
    ) -> tuple[list[dict], int]:
        result = (
            self.query()
            .select("*", count="exact")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return result.data or [], result.count or 0

    async def count_unread(self, user_id: str, org_id: str) -> int:
        result = (
            self.query()
            .select("id", count="exact")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .eq("is_read", False)
            .execute()
        )
        return result.count or 0

    async def mark_read(self, notification_id: str, org_id: str) -> None:
        from datetime import datetime, timezone
        self.query().update(
            {"is_read": True, "read_at": datetime.now(timezone.utc).isoformat()}
        ).eq("id", notification_id).eq("organization_id", org_id).execute()

    async def mark_all_read(self, user_id: str, org_id: str) -> None:
        from datetime import datetime, timezone
        self.query().update(
            {"is_read": True, "read_at": datetime.now(timezone.utc).isoformat()}
        ).eq("user_id", user_id).eq("organization_id", org_id).eq("is_read", False).execute()

    async def create_batch(self, notifications: list[dict]) -> list[dict]:
        result = self.query().insert(notifications).execute()
        return result.data or []
