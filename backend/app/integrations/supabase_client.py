"""Supabase client initialization and helpers."""

from __future__ import annotations

import logging
from typing import Any

from supabase import Client, create_client

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)

_client: Client | None = None
_service_client: Client | None = None


def get_supabase_client() -> Client:
    """Return the anon-key Supabase client (for auth flows)."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
    return _client


def get_service_client() -> Client:
    """Return the service-role Supabase client (bypasses RLS)."""
    global _service_client
    if _service_client is None:
        settings = get_settings()
        _service_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
    return _service_client


async def init_supabase() -> None:
    """Initialize Supabase clients at startup."""
    get_supabase_client()
    get_service_client()
    logger.info("Supabase clients initialized")


async def check_supabase_health() -> dict[str, Any]:
    """Check Supabase connectivity."""
    try:
        client = get_service_client()
        result = client.table("tenants").select("id").limit(1).execute()
        return {"status": "healthy", "latency_ms": 0}
    except Exception as exc:
        logger.error("Supabase health check failed: %s", exc)
        return {"status": "unhealthy", "error": str(exc)}


class SupabaseRepository:
    """Base repository class with Supabase helpers."""

    def __init__(self, table_name: str) -> None:
        self.table_name = table_name

    @property
    def client(self) -> Client:
        return get_service_client()

    def query(self):
        return self.client.table(self.table_name)

    async def get_by_id(self, record_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("id", record_id)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def list_records(
        self,
        org_id: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        offset: int = 0,
        order_by: str = "created_at",
        ascending: bool = False,
    ) -> tuple[list[dict], int]:
        q = self.query().select("*", count="exact").eq("organization_id", org_id)
        if filters:
            for key, value in filters.items():
                if value is not None:
                    q = q.eq(key, value)
        q = q.order(order_by, desc=not ascending).range(offset, offset + limit - 1)
        result = q.execute()
        return result.data or [], result.count or 0

    async def create(self, data: dict) -> dict:
        result = self.query().insert(data).execute()
        return result.data[0] if result.data else {}

    async def update(self, record_id: str, org_id: str, data: dict) -> dict | None:
        result = (
            self.query()
            .update(data)
            .eq("id", record_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data[0] if result.data else None

    async def delete(self, record_id: str, org_id: str) -> bool:
        result = (
            self.query()
            .delete()
            .eq("id", record_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return bool(result.data)

    async def soft_delete(self, record_id: str, org_id: str) -> dict | None:
        from datetime import datetime, timezone
        return await self.update(
            record_id, org_id, {"deleted_at": datetime.now(timezone.utc).isoformat()}
        )
