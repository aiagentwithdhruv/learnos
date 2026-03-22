"""Course repository — DB access for courses and sections."""

from __future__ import annotations

import re
from typing import Any

from app.integrations.supabase_client import SupabaseRepository


class CourseRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("courses")

    async def list_published(
        self,
        org_id: str,
        category: str | None = None,
        difficulty: str | None = None,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        q = (
            self.query()
            .select("*", count="exact")
            .eq("organization_id", org_id)
            .eq("status", "published")
            .is_("deleted_at", "null")
        )
        if category:
            q = q.eq("category", category)
        if difficulty:
            q = q.eq("difficulty", difficulty)
        if search:
            q = q.ilike("title", f"%{search}%")
        q = q.order("created_at", desc=True).range(offset, offset + limit - 1)
        result = q.execute()
        return result.data or [], result.count or 0

    async def list_by_instructor(
        self, org_id: str, instructor_id: str, limit: int = 20, offset: int = 0
    ) -> tuple[list[dict], int]:
        q = (
            self.query()
            .select("*", count="exact")
            .eq("organization_id", org_id)
            .eq("instructor_id", instructor_id)
            .is_("deleted_at", "null")
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
        )
        result = q.execute()
        return result.data or [], result.count or 0

    async def generate_slug(self, org_id: str, title: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        existing = (
            self.query()
            .select("slug")
            .eq("organization_id", org_id)
            .like("slug", f"{slug}%")
            .execute()
        )
        slugs = {r["slug"] for r in (existing.data or [])}
        if slug not in slugs:
            return slug
        i = 2
        while f"{slug}-{i}" in slugs:
            i += 1
        return f"{slug}-{i}"

    async def increment_enrollment_count(self, course_id: str, org_id: str) -> None:
        course = await self.get_by_id(course_id, org_id)
        if course:
            self.query().update(
                {"enrollment_count": (course.get("enrollment_count", 0) + 1)}
            ).eq("id", course_id).execute()


class CourseSectionRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("course_sections")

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

    async def get_next_order_index(self, course_id: str, org_id: str) -> int:
        sections = await self.list_by_course(course_id, org_id)
        if not sections:
            return 0
        return max(s.get("order_index", 0) for s in sections) + 1
