"""Assessment routes — CRUD, submit, grade."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_admin_or_instructor, require_student
from app.schemas.assessments import (
    AssessmentCreateRequest,
    AssessmentSubmitRequest,
    AssessmentUpdateRequest,
    QuestionCreateRequest,
)
from app.services import assessment_service

router = APIRouter(prefix="/assessments", tags=["Assessments"])


@router.get("")
async def list_assessments(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    course_id: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List assessments."""
    assessments, total = await assessment_service.list_assessments(
        user.organization_id, course_id, limit, offset
    )
    return {"data": assessments, "total": total, "message": "ok"}


@router.get("/{assessment_id}")
async def get_assessment(
    assessment_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get assessment detail."""
    assessment = await assessment_service.get_assessment(assessment_id, user.organization_id)
    return {"data": assessment, "message": "ok"}


@router.post("")
async def create_assessment(
    body: AssessmentCreateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Create an assessment."""
    data = body.model_dump()
    data["course_id"] = str(data["course_id"])
    if data.get("section_id"):
        data["section_id"] = str(data["section_id"])
    assessment = await assessment_service.create_assessment(data, user.organization_id)
    return {"data": assessment, "message": "ok"}


@router.patch("/{assessment_id}")
async def update_assessment(
    assessment_id: str,
    body: AssessmentUpdateRequest,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Update an assessment."""
    data = body.model_dump(exclude_none=True)
    assessment = await assessment_service.update_assessment(assessment_id, data, user.organization_id)
    return {"data": assessment, "message": "ok"}


@router.delete("/{assessment_id}")
async def delete_assessment(
    assessment_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Delete an assessment."""
    await assessment_service.delete_assessment(assessment_id, user.organization_id)
    return {"data": None, "message": "Deleted"}


@router.get("/{assessment_id}/questions")
async def get_questions(
    assessment_id: str,
    user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """Get questions for an assessment."""
    randomize = user.is_student
    questions = await assessment_service.get_questions(assessment_id, user.organization_id, randomize)
    # Strip correct_answer for students
    if user.is_student:
        for q in questions:
            q.pop("correct_answer", None)
            q.pop("grading_rubric", None)
    return {"data": questions, "message": "ok"}


@router.post("/{assessment_id}/questions")
async def add_questions(
    assessment_id: str,
    body: list[QuestionCreateRequest],
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Add questions to an assessment."""
    questions = [q.model_dump() for q in body]
    results = await assessment_service.add_questions(assessment_id, questions, user.organization_id)
    return {"data": results, "message": "ok"}


@router.post("/{assessment_id}/submit")
async def submit_assessment(
    assessment_id: str,
    body: AssessmentSubmitRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Submit answers for grading."""
    answers = [{"question_id": str(a.question_id), "answer": a.answer} for a in body.answers]
    result = await assessment_service.submit_assessment(
        assessment_id, user.user_id, user.organization_id, answers
    )
    return {"data": result, "message": "ok"}


@router.get("/{assessment_id}/analytics")
async def get_analytics(
    assessment_id: str,
    user: Annotated[CurrentUser, Depends(require_admin_or_instructor)],
):
    """Get assessment analytics."""
    analytics = await assessment_service.get_assessment_analytics(assessment_id, user.organization_id)
    return {"data": analytics, "message": "ok"}
