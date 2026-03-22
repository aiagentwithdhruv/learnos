"""Analytics routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, require_admin, require_admin_or_instructor
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard")
async def dashboard_metrics(
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get org-wide dashboard metrics."""
    metrics = await analytics_service.get_dashboard_metrics(user.organization_id)
    return {"data": metrics, "message": "ok"}


@router.get("/courses/{course_id}")
async def course_analytics(
    course_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get course-level analytics."""
    analytics = await analytics_service.get_course_analytics(course_id, user.organization_id)
    return {"data": analytics, "message": "ok"}


@router.get("/students/{student_id}")
async def student_analytics(
    student_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get student analytics."""
    analytics = await analytics_service.get_student_analytics(student_id, user.organization_id)
    return {"data": analytics, "message": "ok"}


@router.get("/organization")
async def org_analytics(
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Get organization-wide analytics."""
    analytics = await analytics_service.get_org_analytics(user.organization_id)
    return {"data": analytics, "message": "ok"}


@router.get("/video/{lesson_id}")
async def video_analytics(
    lesson_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get video engagement analytics."""
    analytics = await analytics_service.get_video_analytics(lesson_id, user.organization_id)
    return {"data": analytics, "message": "ok"}


@router.get("/ai-usage")
async def ai_usage(
    user: Annotated[CurrentUser, Depends(require_admin)],
):
    """Get AI usage metrics."""
    metrics = await analytics_service.get_ai_usage(user.organization_id)
    return {"data": metrics, "message": "ok"}


@router.get("/at-risk")
async def at_risk_learners(
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get at-risk learner list."""
    learners = await analytics_service.get_at_risk_learners(user.organization_id)
    return {"data": learners, "message": "ok"}
