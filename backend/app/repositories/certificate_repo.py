"""Certificate repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class CertificateRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("certificates")

    async def list_by_user(self, user_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .order("issued_at", desc=True)
            .execute()
        )
        return result.data or []

    async def get_by_verification_code(self, code: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("verification_code", code)
            .maybe_single()
            .execute()
        )
        return result.data
