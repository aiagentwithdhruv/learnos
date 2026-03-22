"""Assessment repository."""

from __future__ import annotations

from app.integrations.supabase_client import SupabaseRepository


class AssessmentRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("assessments")

    async def list_by_course(self, course_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("course_id", course_id)
            .eq("organization_id", org_id)
            .order("created_at")
            .execute()
        )
        return result.data or []


class AssessmentQuestionRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("assessment_questions")

    async def list_by_assessment(self, assessment_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("assessment_id", assessment_id)
            .eq("organization_id", org_id)
            .order("order_index")
            .execute()
        )
        return result.data or []


class AssessmentSubmissionRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("assessment_submissions")

    async def get_latest(self, assessment_id: str, user_id: str, org_id: str) -> dict | None:
        result = (
            self.query()
            .select("*")
            .eq("assessment_id", assessment_id)
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .order("attempt_number", desc=True)
            .limit(1)
            .maybe_single()
            .execute()
        )
        return result.data

    async def count_attempts(self, assessment_id: str, user_id: str, org_id: str) -> int:
        result = (
            self.query()
            .select("id", count="exact")
            .eq("assessment_id", assessment_id)
            .eq("user_id", user_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.count or 0

    async def list_by_assessment(
        self, assessment_id: str, org_id: str, limit: int = 20, offset: int = 0
    ) -> tuple[list[dict], int]:
        result = (
            self.query()
            .select("*", count="exact")
            .eq("assessment_id", assessment_id)
            .eq("organization_id", org_id)
            .order("submitted_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return result.data or [], result.count or 0


class AssessmentAnswerRepository(SupabaseRepository):
    def __init__(self) -> None:
        super().__init__("assessment_answers")

    async def list_by_submission(self, submission_id: str, org_id: str) -> list[dict]:
        result = (
            self.query()
            .select("*")
            .eq("submission_id", submission_id)
            .eq("organization_id", org_id)
            .execute()
        )
        return result.data or []

    async def create_batch(self, answers: list[dict]) -> list[dict]:
        result = self.query().insert(answers).execute()
        return result.data or []
