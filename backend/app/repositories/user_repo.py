"""User repository — DB access for users and profiles."""

from __future__ import annotations

from typing import Any

from app.integrations.supabase_client import SupabaseRepository


class UserRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("users")

    async def get_by_auth_id(self, auth_id: str) -> dict | None:
        result = self.query().select("*").eq("auth_id", auth_id).maybe_single().execute()
        return result.data

    async def get_by_email(self, email: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("email", email)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def list_by_org(
        self, org_id: str, role: str | None = None, limit: int = 20, offset: int = 0
    ) -> tuple[list[dict], int]:
        filters = {"role": role} if role else None
        return await self.list_records(org_id, filters=filters, limit=limit, offset=offset)

    async def update_last_login(self, user_id: str) -> None:
        from datetime import datetime, timezone
        self.query().update(
            {"last_login_at": datetime.now(timezone.utc).isoformat()}
        ).eq("id", user_id).execute()


class UserProfileRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("user_profiles")

    async def get_by_user_id(self, user_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def upsert(self, user_id: str, org_id: str, data: dict) -> dict:
        data["user_id"] = user_id
        data["organization_id"] = org_id
        result = self.query().upsert(data, on_conflict="user_id").execute()
        return result.data[0] if result.data else {}
