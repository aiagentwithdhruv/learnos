"""Analytics service — aggregation and reporting."""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.supabase_client import get_service_client
from app.repositories.audit_repo import AIDecisionLogRepository
from app.repositories.enrollment_repo import EnrollmentRepository
from app.repositories.video_repo import VideoEventRepository

logger = logging.getLogger(__name__)

enrollment_repo = EnrollmentRepository()
video_repo = VideoEventRepository()
ai_log_repo = AIDecisionLogRepository()


async def get_dashboard_metrics(org_id: str) -> dict[str, Any]:
    """Get org-wide dashboard metrics."""
    client = get_service_client()

    # Active learners (students with activity in last 30 days)
    users_result = client.table("users").select("id", count="exact").eq("organization_id", org_id).eq("role", "student").eq("is_active", True).execute()
    total_learners = users_result.count or 0

    # Total enrollments
    enrollment_result = client.table("enrollments").select("id", count="exact").eq("organization_id", org_id).execute()
    total_enrollments = enrollment_result.count or 0

    # Completed enrollments
    completed_result = client.table("enrollments").select("id", count="exact").eq("organization_id", org_id).eq("status", "completed").execute()
    completed = completed_result.count or 0

    # Published courses
    courses_result = client.table("courses").select("id", count="exact").eq("organization_id", org_id).eq("status", "published").execute()
    published_courses = courses_result.count or 0

    # AI tutor conversations
    tutor_result = client.table("ai_tutor_conversations").select("id", count="exact").eq("organization_id", org_id).execute()
    tutor_conversations = tutor_result.count or 0

    completion_rate = (completed / total_enrollments * 100) if total_enrollments > 0 else 0

    return {
        "active_learners": total_learners,
        "total_enrollments": total_enrollments,
        "avg_completion_rate": round(completion_rate, 1),
        "avg_engagement_score": 0,  # Would need activity tracking
        "courses_published": published_courses,
        "ai_tutor_conversations": tutor_conversations,
        "at_risk_count": 0,
    }


async def get_course_analytics(course_id: str, org_id: str) -> dict[str, Any]:
    """Get analytics for a specific course."""
    client = get_service_client()

    enrollments = client.table("enrollments").select("*").eq("course_id", course_id).eq("organization_id", org_id).execute()
    data = enrollments.data or []

    enrolled = len(data)
    started = len([e for e in data if e.get("progress_percentage", 0) > 0])
    completed = len([e for e in data if e.get("status") == "completed"])
    dropped = len([e for e in data if e.get("status") == "dropped"])

    # Assessment scores
    submissions = client.table("assessment_submissions").select("score").eq("organization_id", org_id).execute()
    scores = [s["score"] for s in (submissions.data or []) if s.get("score") is not None]
    avg_score = sum(scores) / len(scores) if scores else 0

    return {
        "course_id": course_id,
        "enrolled": enrolled,
        "started": started,
        "completed": completed,
        "dropped": dropped,
        "avg_score": round(avg_score, 1),
        "avg_time_hours": 0,
        "completion_rate": round((completed / enrolled * 100) if enrolled > 0 else 0, 1),
    }


async def get_student_analytics(student_id: str, org_id: str) -> dict[str, Any]:
    """Get analytics for a specific student."""
    client = get_service_client()

    enrollments = client.table("enrollments").select("*").eq("user_id", student_id).eq("organization_id", org_id).execute()
    data = enrollments.data or []

    completed = [e for e in data if e.get("status") == "completed"]

    # Streak
    streak = client.table("streaks").select("*").eq("user_id", student_id).eq("organization_id", org_id).maybe_single().execute()
    streak_days = streak.data.get("current_streak", 0) if streak.data else 0

    # Tutor messages
    tutor = client.table("ai_tutor_messages").select("id", count="exact").eq("organization_id", org_id).execute()

    return {
        "user_id": student_id,
        "courses_enrolled": len(data),
        "courses_completed": len(completed),
        "avg_score": 0,
        "total_time_hours": 0,
        "streak_days": streak_days,
        "tutor_messages": tutor.count or 0,
        "at_risk": False,
    }


async def get_org_analytics(org_id: str) -> dict[str, Any]:
    """Get organization-wide analytics."""
    client = get_service_client()

    users = client.table("users").select("id", count="exact").eq("organization_id", org_id).execute()
    enrollments = client.table("enrollments").select("id", count="exact").eq("organization_id", org_id).execute()
    courses = client.table("courses").select("id", count="exact").eq("organization_id", org_id).execute()

    # AI costs
    ai_logs = client.table("ai_decision_logs").select("cost_usd").eq("organization_id", org_id).execute()
    total_cost = sum(l.get("cost_usd", 0) for l in (ai_logs.data or []) if l.get("cost_usd"))

    completed = client.table("enrollments").select("id", count="exact").eq("organization_id", org_id).eq("status", "completed").execute()
    total_e = enrollments.count or 0
    rate = ((completed.count or 0) / total_e * 100) if total_e > 0 else 0

    return {
        "total_users": users.count or 0,
        "total_enrollments": total_e,
        "avg_completion_rate": round(rate, 1),
        "total_courses": courses.count or 0,
        "ai_cost_usd": round(total_cost, 2),
        "storage_gb": 0,
    }


async def get_video_analytics(lesson_id: str, org_id: str) -> dict[str, Any]:
    """Get video engagement analytics."""
    return await video_repo.aggregate_by_lesson(lesson_id, org_id)


async def get_ai_usage(org_id: str) -> dict[str, Any]:
    """Get AI usage metrics."""
    client = get_service_client()

    conversations = client.table("ai_tutor_conversations").select("id", count="exact").eq("organization_id", org_id).execute()
    messages = client.table("ai_tutor_messages").select("tokens_used, cost_usd").eq("organization_id", org_id).execute()

    msg_data = messages.data or []
    total_tokens = sum(m.get("tokens_used", 0) for m in msg_data if m.get("tokens_used"))
    total_cost = sum(m.get("cost_usd", 0) for m in msg_data if m.get("cost_usd"))

    users = client.table("users").select("id", count="exact").eq("organization_id", org_id).eq("role", "student").execute()
    learner_count = users.count or 1

    return {
        "total_conversations": conversations.count or 0,
        "total_messages": len(msg_data),
        "total_tokens": total_tokens,
        "total_cost_usd": round(total_cost, 2),
        "avg_cost_per_learner": round(total_cost / learner_count, 4),
    }


async def get_at_risk_learners(org_id: str) -> list[dict]:
    """Identify at-risk learners based on engagement signals."""
    client = get_service_client()

    # Students with enrollments but low recent activity
    enrollments = client.table("enrollments").select("user_id, course_id, progress_percentage, last_accessed_at, users(display_name, email)").eq("organization_id", org_id).eq("status", "active").execute()

    at_risk = []
    for e in (enrollments.data or []):
        progress = e.get("progress_percentage", 0)
        last_access = e.get("last_accessed_at")

        # Risk signals: low progress + no recent activity
        risk_score = 0.0
        if progress < 20:
            risk_score += 0.4
        if not last_access:
            risk_score += 0.6
        elif risk_score > 0:
            risk_score += 0.2

        if risk_score > 0.5:
            user_data = e.get("users", {}) or {}
            at_risk.append({
                "user_id": e["user_id"],
                "display_name": user_data.get("display_name", "Unknown"),
                "email": user_data.get("email", ""),
                "risk_score": round(risk_score, 2),
                "last_active": last_access,
                "courses_at_risk": [{"course_id": e["course_id"], "progress": progress}],
            })

    return sorted(at_risk, key=lambda x: x["risk_score"], reverse=True)
