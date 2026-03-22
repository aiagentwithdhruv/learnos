"""Admin routes — user management, AI config, system health."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, require_admin
from app.repositories.audit_repo import AuditLogRepository
from app.repositories.user_repo import UserRepository

router = APIRouter(prefix="/admin", tags=["Admin"])

user_repo = UserRepository()
audit_repo = AuditLogRepository()


@router.get("/users")
async def list_users(
    user: Annotated[CurrentUser, Depends(require_admin)],
    role: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List all users in the organization."""
    users, total = await user_repo.list_by_org(user.organization_id, role, limit, offset)
    return {"data": users, "total": total, "message": "ok"}


@router.patch("/users/{user_id}")
async def update_user(
    user_id: str,
    body: dict,
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Update a user's role or status."""
    allowed = {"role", "is_active", "display_name"}
    data = {k: v for k, v in body.items() if k in allowed}
    result = await user_repo.update(user_id, user.organization_id, data)
    return {"data": result, "message": "ok"}


@router.delete("/users/{user_id}")
async def deactivate_user(
    user_id: str,
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Deactivate a user."""
    result = await user_repo.update(user_id, user.organization_id, {"is_active": False})
    return {"data": result, "message": "User deactivated"}


@router.get("/config/ai")
async def get_ai_config(
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Get AI configuration."""
    from app.core.config import get_settings
    settings = get_settings()
    return {
        "data": {
            "tutor_model": "gpt-4o",
            "classification_model": "gpt-4o-mini",
            "embedding_model": "text-embedding-3-small",
            "daily_cost_limit_usd": settings.AI_DAILY_COST_LIMIT_USD,
            "max_messages_per_minute": settings.AI_TUTOR_MAX_MESSAGES_PER_MINUTE,
        },
        "message": "ok",
    }


@router.patch("/config/ai")
async def update_ai_config(
    body: dict,
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Update AI configuration (stored in tenant settings)."""
    from app.integrations.supabase_client import get_service_client
    client = get_service_client()
    tenant = client.table("tenants").select("settings").eq("id", user.organization_id).maybe_single().execute()
    settings = (tenant.data or {}).get("settings", {})
    settings["ai_config"] = body
    client.table("tenants").update({"settings": settings}).eq("id", user.organization_id).execute()
    return {"data": settings["ai_config"], "message": "ok"}


@router.get("/audit-logs")
async def list_audit_logs(
    user: Annotated[CurrentUser, Depends(require_admin)],
    resource_type: str | None = None,
    action: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    """List audit logs."""
    logs, total = await audit_repo.list_logs(
        user.organization_id, resource_type, action, limit=limit, offset=offset
    )
    return {"data": logs, "total": total, "message": "ok"}


@router.get("/system/health")
async def system_health(
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """System health overview."""
    from app.integrations.redis_client import check_redis_health
    from app.integrations.supabase_client import check_supabase_health
    db = await check_supabase_health()
    redis = await check_redis_health()
    return {"data": {"database": db, "redis": redis}, "message": "ok"}
