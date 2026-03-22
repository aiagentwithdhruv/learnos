"""Recommendation batch worker — recompute recommendations for all users."""

from __future__ import annotations

import logging

from app.integrations.redis_client import cache_set
from app.integrations.supabase_client import get_service_client
from app.services.recommendation_service import _compute_recommendations

logger = logging.getLogger(__name__)

REC_CACHE_TTL = 6 * 3600


async def run_recommendation_batch() -> None:
    """Recompute recommendations for all active students."""
    logger.info("Starting recommendation batch computation")

    client = get_service_client()
    users = client.table("users").select("id, organization_id").eq("role", "student").eq("is_active", True).execute()

    count = 0
    for user in (users.data or []):
        user_id = user["id"]
        org_id = user["organization_id"]

        try:
            recs = await _compute_recommendations(user_id, org_id, limit=10)
            await cache_set(f"rec:{user_id}", recs, ttl_seconds=REC_CACHE_TTL)
            count += 1
        except Exception as exc:
            logger.error("Failed to compute recs for user %s: %s", user_id, exc)

    logger.info("Recommendation batch complete: %d users processed", count)
