"""Enrollment repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class EnrollmentRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("enrollments")

    async def get_enrollment(self, user_id: str, course_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def list_by_user(self, user_id: str, org_id: str, status: str | None = None) -> list[dict]:
        q = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
        )
        if status:
            q = q.eq("status", status)
        result = q.order("enrolled_at", desc=True).execute()
        return result.data or []

    async def list_by_course(
        self, course_id: str, org_id: str, limit: int = 20, offset: int = 0
    ) -> tuple[list[dict], int]:
        result = (
            self.query()
            .select("*, users(display_name, email)", count="exact")
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .order("enrolled_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return result.data or [], result.count or 0

    async def update_progress(self, enrollment_id: str, org_id: str, progress: float) -> None:
        data = {"progress_percentage": progress}
        if progress >= 100.0:
            from datetime import datetime, timezone
            data["status"] = "completed"
            data["completed_at"] = datetime.now(timezone.utc).isoformat()
        self.query().update(data).eq("id", enrollment_id).eq("organization_id", org_id).execute()
