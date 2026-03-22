"""Recommendation repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class RecommendationRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("recommendations")

    async def list_by_user(self, user_id: str, org_id: str, limit: int = 10) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .eq("is_dismissed", False)
            .order("rank")
            .limit(limit)
            .execute()
        )
        return result.data or []

    async def delete_by_user(self, user_id: str, org_id: str) -> None:
        self.query().delete().eq("user_id", user_id).eq("organization_id", org_id).execute()

    async def create_batch(self, records: list[dict]) -> list[dict]:
        result = self.query().insert(records).execute()
        return result.data or []


class RecommendationFeedbackRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("recommendation_feedback")

    async def list_by_user(self, user_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []
