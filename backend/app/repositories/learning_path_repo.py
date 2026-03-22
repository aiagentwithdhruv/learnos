"""Learning path repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class LearningPathRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("learning_paths")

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

    async def list_templates(self, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("organization_id", org_id)
            .eq("is_template", True)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []


class LearningPathNodeRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("learning_path_nodes")

    async def list_by_path(self, path_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("path_id", path_id)
            .eq("organization_id", org_id)
            .order("order_index")
            .execute()
        )
        return result.data or []

    async def update_status(self, node_id: str, org_id: str, status: str) -> dict | None:
        data = {"status": status}
        if status == "completed":
            from datetime import datetime, timezone
            data["completed_at"] = datetime.now(timezone.utc).isoformat()
        return await self.update(node_id, org_id, data)

    async def delete_by_path(self, path_id: str, org_id: str) -> None:
        self.query().delete().eq("path_id", path_id).eq("organization_id", org_id).execute()
