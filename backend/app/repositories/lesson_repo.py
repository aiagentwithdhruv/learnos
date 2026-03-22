"""Lesson repository — DB access for lessons and lesson content."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class LessonRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("lessons")

    async def list_by_section(self, section_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("section_id", section_id)
            .eq("organization_id", org_id)
            .order("order_index")
            .execute()
        )
        return result.data or []

    async def list_by_course(self, course_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .order("order_index")
            .execute()
        )
        return result.data or []

    async def get_next_order_index(self, section_id: str, org_id: str) -> int:
        lessons = await self.list_by_section(section_id, org_id)
        if not lessons:
            return 0
        return max(l.get("order_index", 0) for l in lessons) + 1

    async def count_by_course(self, course_id: str, org_id: str) -> int:
        result = (
            self.query()
            .select("id", count="exact")
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.count or 0


class LessonContentRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("lesson_content")

    async def list_by_lesson(self, lesson_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("lesson_id", lesson_id)
            .eq("organization_id", org_id)
            .order("chunk_index")
            .execute()
        )
        return result.data or []

    async def search_similar(
        self,
        org_id: str,
        query_embedding: list[float],
        course_id: str | None = None,
        lesson_id: str | None = None,
        limit: int = 5,
    ) -> list[dict]:
        """Vector similarity search for RAG retrieval."""
        from app.integrations.supabase_client import get_service_client

        client = get_service_client()
        params = {
            "query_embedding": query_embedding,
            "match_count": limit,
            "filter_org_id": org_id,
        }
        if course_id:
            params["filter_course_id"] = course_id
        if lesson_id:
            params["filter_lesson_id"] = lesson_id

        result = client.rpc("match_lesson_content", params).execute()
        return result.data or []

    async def delete_by_lesson(self, lesson_id: str, org_id: str) -> None:
        self.query().delete().eq("lesson_id", lesson_id).eq("organization_id", org_id).execute()
