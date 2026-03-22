"""Progress repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class ProgressRecordRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("progress_records")

    async def get_by_user_course(self, user_id: str, course_id: str, org_id: str) -> dict | None:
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

    async def list_by_user(self, user_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []

    async def upsert(self, data: dict) -> dict:
        result = self.query().upsert(data, on_conflict="user_id,course_id").execute()
        return result.data[0] if result.data else {}


class LessonProgressRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("lesson_progress")

    async def get_by_user_lesson(self, user_id: str, lesson_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("lesson_id", lesson_id)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def list_by_user_course(self, user_id: str, course_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []

    async def upsert(self, data: dict) -> dict:
        result = self.query().upsert(data, on_conflict="user_id,lesson_id").execute()
        return result.data[0] if result.data else {}

    async def count_completed(self, user_id: str, course_id: str, org_id: str) -> int:
        result = (
            self.query()
            .select("id", count="exact")
            .eq("user_id", user_id)
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .eq("status", "completed")
            .execute()
        )
        return result.count or 0


class StreakRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("streaks")

    async def get_by_user(self, user_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .maybe_single()
            .execute()
        )
        return result.data

    async def upsert(self, data: dict) -> dict:
        result = self.query().upsert(data, on_conflict="user_id").execute()
        return result.data[0] if result.data else {}
