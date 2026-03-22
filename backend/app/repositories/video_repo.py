"""Video events repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class VideoEventRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("video_events")

    async def create_batch(self, events: list[dict]) -> list[dict]:
        result = self.query().insert(events).execute()
        return result.data or []

    async def list_by_lesson_user(
        self, lesson_id: str, user_id: str, org_id: str
    ) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("lesson_id", lesson_id)
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .order("created_at")
            .execute()
        )
        return result.data or []

    async def aggregate_by_lesson(self, lesson_id: str, org_id: str) -> dict:
        result = (
            self.query()
            .select("*")
            .eq("lesson_id", lesson_id)
            .eq("organization_id", org_id)
            .execute()
        )
        events = result.data or []
        total_views = len({e["user_id"] for e in events if e.get("event_type") == "play"})
        completes = len({e["user_id"] for e in events if e.get("event_type") == "complete"})
        return {
            "total_views": total_views,
            "completion_rate": (completes / total_views * 100) if total_views > 0 else 0,
            "total_events": len(events),
        }
