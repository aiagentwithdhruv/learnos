"""Recommendation service — collaborative + content-based filtering."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import numpy as np

from app.integrations.redis_client import cache_get, cache_set
from app.repositories.course_repo import CourseRepository
from app.repositories.enrollment_repo import EnrollmentRepository
from app.repositories.recommendation_repo import RecommendationFeedbackRepository, RecommendationRepository
from app.repositories.user_repo import UserProfileRepository

logger = logging.getLogger(__name__)

rec_repo = RecommendationRepository()
feedback_repo = RecommendationFeedbackRepository()
course_repo = CourseRepository()
enrollment_repo = EnrollmentRepository()
profile_repo = UserProfileRepository()

# Cache TTL for recommendations: 6 hours
REC_CACHE_TTL = 6 * 3600


async def get_recommendations(user_id: str, org_id: str, limit: int = 10) -> list[dict]:
    """Get personalized recommendations for a user (cached)."""
    cache_key = f"rec:{user_id}"
    cached = await cache_get(cache_key)
    if cached:
        return cached[:limit]

    # Compute fresh recommendations
    recs = await _compute_recommendations(user_id, org_id, limit)

    # Cache the result
    await cache_set(cache_key, recs, ttl_seconds=REC_CACHE_TTL)
    return recs


async def get_trending(org_id: str, limit: int = 10) -> list[dict]:
    """Get trending courses across the organization."""
    courses, _ = await course_repo.list_published(org_id, limit=limit)
    # Sort by enrollment_count (most popular)
    return sorted(courses, key=lambda c: c.get("enrollment_count", 0), reverse=True)[:limit]


async def get_similar_courses(course_id: str, org_id: str, limit: int = 5) -> list[dict]:
    """Get courses similar to a given course (content-based)."""
    target = await course_repo.get_by_id(course_id, org_id)
    if not target:
        return []

    courses, _ = await course_repo.list_published(org_id, limit=100)
    scored = []
    for course in courses:
        if course["id"] == course_id:
            continue
        score = _content_similarity(target, course)
        scored.append({**course, "_score": score})

    scored.sort(key=lambda x: x["_score"], reverse=True)
    return scored[:limit]


async def submit_feedback(user_id: str, org_id: str, data: dict) -> dict:
    """Submit feedback on a recommendation."""
    feedback = await feedback_repo.create({
        "organization_id": org_id,
        "user_id": user_id,
        "recommendation_id": data["recommendation_id"],
        "course_id": data["course_id"],
        "feedback": data["feedback"],
    })

    # Invalidate cache so next fetch recomputes
    from app.integrations.redis_client import cache_delete
    await cache_delete(f"rec:{user_id}")

    return feedback


async def submit_onboarding(user_id: str, org_id: str, preferences: dict) -> dict:
    """Process onboarding preferences for cold-start handling."""
    await profile_repo.upsert(user_id, org_id, {
        "goals": preferences.get("goals", []),
        "interests": preferences.get("interests", []),
        "experience_level": preferences.get("experience_level", "beginner"),
        "role_title": preferences.get("role_title"),
        "daily_time_budget_minutes": preferences.get("daily_time_budget_minutes", 30),
        "onboarding_completed": True,
    })

    # Generate initial recommendations
    recs = await _compute_recommendations(user_id, org_id, 10)
    await cache_set(f"rec:{user_id}", recs, ttl_seconds=REC_CACHE_TTL)
    return {"message": "Onboarding complete", "recommendations": len(recs)}


async def _compute_recommendations(user_id: str, org_id: str, limit: int = 10) -> list[dict]:
    """Hybrid recommendation: collaborative + content-based filtering."""
    # Get user profile
    profile = await profile_repo.get_by_user_id(user_id, org_id)
    interests = profile.get("interests", []) if profile else []
    experience = profile.get("experience_level", "beginner") if profile else "beginner"

    # Get enrolled courses (to exclude)
    enrollments = await enrollment_repo.list_by_user(user_id, org_id)
    enrolled_ids = {e["course_id"] for e in enrollments}

    # Get all published courses
    courses, _ = await course_repo.list_published(org_id, limit=200)
    candidates = [c for c in courses if c["id"] not in enrolled_ids]

    if not candidates:
        return []

    # Score each candidate
    scored = []
    for course in candidates:
        content_score = _content_score(course, interests, experience)
        collab_score = _collaborative_score(course, enrollments, courses)
        # Weighted hybrid: 60% content, 40% collaborative
        final_score = 0.6 * content_score + 0.4 * collab_score
        scored.append({
            "course_id": course["id"],
            "score": round(final_score, 4),
            "reason": _generate_reason(course, interests),
            "algorithm": "hybrid",
            "course": course,
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:limit]


def _content_score(course: dict, interests: list[str], experience: str) -> float:
    """Content-based scoring: match course attributes to user profile."""
    score = 0.0
    tags = [t.lower() for t in course.get("tags", [])]
    category = (course.get("category") or "").lower()
    difficulty = course.get("difficulty", "beginner")

    # Interest matching
    for interest in interests:
        interest_lower = interest.lower()
        if interest_lower in tags or interest_lower in category:
            score += 0.3
        if interest_lower in (course.get("title", "").lower()):
            score += 0.2

    # Difficulty matching
    diff_map = {"beginner": 0, "intermediate": 1, "advanced": 2, "expert": 3}
    user_level = diff_map.get(experience, 0)
    course_level = diff_map.get(difficulty, 0)
    diff_gap = abs(user_level - course_level)
    if diff_gap == 0:
        score += 0.3
    elif diff_gap == 1:
        score += 0.15

    # Popularity signal
    enrollment_count = course.get("enrollment_count", 0)
    if enrollment_count > 100:
        score += 0.1
    elif enrollment_count > 10:
        score += 0.05

    # Rating signal
    rating = course.get("rating_avg", 0)
    if rating >= 4.5:
        score += 0.1
    elif rating >= 4.0:
        score += 0.05

    return min(score, 1.0)


def _collaborative_score(course: dict, user_enrollments: list[dict], all_courses: list[dict]) -> float:
    """Simple collaborative filtering: courses enrolled by similar users."""
    # In production, this would use a user-item matrix and ALS/neural CF.
    # For MVP, we approximate with tag overlap and category co-occurrence.
    if not user_enrollments:
        return 0.2  # Cold start baseline

    user_categories = set()
    user_tags = set()
    for enrollment in user_enrollments:
        e_course = next((c for c in all_courses if c["id"] == enrollment.get("course_id")), None)
        if e_course:
            if e_course.get("category"):
                user_categories.add(e_course["category"])
            user_tags.update(e_course.get("tags", []))

    score = 0.0
    if course.get("category") in user_categories:
        score += 0.4
    course_tags = set(course.get("tags", []))
    overlap = len(user_tags & course_tags)
    if overlap > 0:
        score += min(0.3, overlap * 0.1)

    return min(score, 1.0)


def _content_similarity(target: dict, candidate: dict) -> float:
    """Compute content similarity between two courses."""
    target_tags = set(t.lower() for t in target.get("tags", []))
    cand_tags = set(t.lower() for t in candidate.get("tags", []))
    overlap = len(target_tags & cand_tags)
    union = len(target_tags | cand_tags)
    jaccard = overlap / union if union > 0 else 0

    same_category = 0.3 if target.get("category") == candidate.get("category") else 0
    same_difficulty = 0.2 if target.get("difficulty") == candidate.get("difficulty") else 0

    return jaccard * 0.5 + same_category + same_difficulty


def _generate_reason(course: dict, interests: list[str]) -> str:
    """Generate a human-readable recommendation reason."""
    tags = course.get("tags", [])
    matching = [i for i in interests if i.lower() in [t.lower() for t in tags]]
    if matching:
        return f"Because you're interested in {', '.join(matching[:2])}"
    if course.get("enrollment_count", 0) > 50:
        return "Popular among learners in your organization"
    return f"Recommended based on your {course.get('difficulty', 'beginner')} level"
