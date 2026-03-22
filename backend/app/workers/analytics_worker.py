"""Analytics aggregation worker."""

from __future__ import annotations

import logging

from app.integrations.supabase_client import get_service_client

logger = logging.getLogger(__name__)


async def run_analytics_aggregation() -> None:
    """Aggregate video events and progress data."""
    logger.info("Starting analytics aggregation")

    client = get_service_client()

    # Get all organizations
    orgs = client.table("tenants").select("id").execute()

    for org in (orgs.data or []):
        org_id = org["id"]

        try:
            # Update enrollment progress percentages
            enrollments = client.table("enrollments").select("id, user_id, course_id").eq("organization_id", org_id).eq("status", "active").execute()

            for enrollment in (enrollments.data or []):
                # Count completed lessons
                completed = client.table("lesson_progress").select("id", count="exact").eq("user_id", enrollment["user_id"]).eq("course_id", enrollment["course_id"]).eq("organization_id", org_id).eq("status", "completed").execute()

                total = client.table("lessons").select("id", count="exact").eq("course_id", enrollment["course_id"]).eq("organization_id", org_id).execute()

                if total.count and total.count > 0:
                    pct = ((completed.count or 0) / total.count) * 100
                    client.table("enrollments").update({"progress_percentage": round(pct, 1)}).eq("id", enrollment["id"]).execute()

            logger.info("Aggregated analytics for org %s", org_id)

        except Exception as exc:
            logger.error("Analytics aggregation failed for org %s: %s", org_id, exc)

    logger.info("Analytics aggregation complete")
