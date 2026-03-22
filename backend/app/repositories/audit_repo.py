"""Audit log repository."""

from __future__ import annotations

from typing import Any

from app.integrations.supabase_client import SupabaseRepository


class AuditLogRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("audit_logs")

    async def log_action(
        self,
        org_id: str,
        actor_id: str | None,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        details: dict[str, Any] | None = None,
        ip_address: str | None = None,
    ) -> dict:
        return await self.create({
            "organization_id": org_id,
            "actor_id": actor_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": details or {},
            "ip_address": ip_address,
        })

    async def list_logs(
        self,
        org_id: str,
        resource_type: str | None = None,
        action: str | None = None,
        actor_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        q = (
            self.query()
            .select("*", count="exact")
            .eq("organization_id", org_id)
        )
        if resource_type:
            q = q.eq("resource_type", resource_type)
        if action:
            q = q.eq("action", action)
        if actor_id:
            q = q.eq("actor_id", actor_id)
        q = q.order("created_at", desc=True).range(offset, offset + limit - 1)
        result = q.execute()
        return result.data or [], result.count or 0


class AIDecisionLogRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("ai_decision_logs")

    async def log_decision(
        self,
        org_id: str,
        user_id: str | None,
        agent_type: str,
        model: str,
        decision: dict[str, Any],
        input_tokens: int = 0,
        output_tokens: int = 0,
        confidence: float | None = None,
        cost_usd: float | None = None,
        latency_ms: int | None = None,
        success: bool = True,
        error: str | None = None,
    ) -> dict:
        return await self.create({
            "organization_id": org_id,
            "user_id": user_id,
            "agent_type": agent_type,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "decision": decision,
            "confidence": confidence,
            "cost_usd": cost_usd,
            "latency_ms": latency_ms,
            "success": success,
            "error": error,
        })
