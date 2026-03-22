"""Health check endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from typing import Annotated

from app.core.security import CurrentUser, require_admin

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """Basic health check — returns 200 if API is running."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/health/detailed")
async def detailed_health_check(user: Annotated[CurrentUser, Depends(require_admin)]):
    """Detailed health check — component-level status. Admin only."""
    from app.integrations.redis_client import check_redis_health
    from app.integrations.s3_client import check_s3_health
    from app.integrations.supabase_client import check_supabase_health
    from app.integrations.openai_client import check_openai_health

    db = await check_supabase_health()
    redis = await check_redis_health()
    s3 = await check_s3_health()
    openai = await check_openai_health()

    components = {"database": db, "redis": redis, "s3": s3, "openai": openai}
    overall = "healthy" if all(c.get("status") == "healthy" for c in components.values()) else "degraded"

    return {
        "status": overall,
        "version": "1.0.0",
        "components": components,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
