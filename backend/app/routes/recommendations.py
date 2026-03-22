"""Recommendation routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_student
from app.schemas.recommendations import OnboardingPreferencesRequest, RecommendationFeedbackRequest
from app.services import recommendation_service

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("")
async def get_recommendations(
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get personalized recommendations."""
    recs = await recommendation_service.get_recommendations(user.user_id, user.organization_id)
    return {"data": recs, "message": "ok"}


@router.get("/trending")
async def get_trending(
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get trending courses."""
    courses = await recommendation_service.get_trending(user.organization_id)
    return {"data": courses, "message": "ok"}


@router.get("/similar/{course_id}")
async def get_similar(
    course_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get similar courses."""
    courses = await recommendation_service.get_similar_courses(course_id, user.organization_id)
    return {"data": courses, "message": "ok"}


@router.post("/feedback")
async def submit_feedback(
    body: RecommendationFeedbackRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Submit feedback on a recommendation."""
    result = await recommendation_service.submit_feedback(
        user.user_id, user.organization_id, body.model_dump()
    )
    return {"data": result, "message": "ok"}


@router.post("/onboarding")
async def onboarding(
    body: OnboardingPreferencesRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Submit onboarding preferences for cold-start."""
    result = await recommendation_service.submit_onboarding(
        user.user_id, user.organization_id, body.model_dump()
    )
    return {"data": result, "message": "ok"}
