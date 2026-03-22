"""Assessment service — grading, analytics, adaptive difficulty."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.integrations.openai_client import chat_completion
from app.repositories.assessment_repo import (
    AssessmentAnswerRepository,
    AssessmentQuestionRepository,
    AssessmentRepository,
    AssessmentSubmissionRepository,
)
from app.repositories.audit_repo import AIDecisionLogRepository

logger = logging.getLogger(__name__)

assessment_repo = AssessmentRepository()
question_repo = AssessmentQuestionRepository()
submission_repo = AssessmentSubmissionRepository()
answer_repo = AssessmentAnswerRepository()
ai_log_repo = AIDecisionLogRepository()


async def list_assessments(org_id: str, course_id: str | None = None, limit: int = 20, offset: int = 0) -> tuple[list[dict], int]:
    """List assessments, optionally filtered by course."""
    filters = {}
    if course_id:
        filters["course_id"] = course_id
    return await assessment_repo.list_records(org_id, filters=filters, limit=limit, offset=offset)


async def get_assessment(assessment_id: str, org_id: str) -> dict:
    """Get an assessment by ID."""
    assessment = await assessment_repo.get_by_id(assessment_id, org_id)
    if not assessment:
        raise NotFoundError("Assessment", assessment_id)
    return assessment


async def create_assessment(data: dict, org_id: str) -> dict:
    """Create an assessment."""
    return await assessment_repo.create({**data, "organization_id": org_id})


async def update_assessment(assessment_id: str, data: dict, org_id: str) -> dict:
    """Update an assessment."""
    clean = {k: v for k, v in data.items() if v is not None}
    updated = await assessment_repo.update(assessment_id, org_id, clean)
    if not updated:
        raise NotFoundError("Assessment", assessment_id)
    return updated


async def delete_assessment(assessment_id: str, org_id: str) -> None:
    """Delete an assessment."""
    await assessment_repo.delete(assessment_id, org_id)


async def add_questions(assessment_id: str, questions: list[dict], org_id: str) -> list[dict]:
    """Add questions to an assessment."""
    results = []
    for q in questions:
        q["assessment_id"] = assessment_id
        q["organization_id"] = org_id
        created = await question_repo.create(q)
        results.append(created)
    return results


async def get_questions(assessment_id: str, org_id: str, randomize: bool = False) -> list[dict]:
    """Get questions for an assessment."""
    questions = await question_repo.list_by_assessment(assessment_id, org_id)
    if randomize:
        import random
        random.shuffle(questions)
    return questions


async def submit_assessment(
    assessment_id: str,
    user_id: str,
    org_id: str,
    answers: list[dict],
) -> dict:
    """Submit answers and grade an assessment."""
    assessment = await get_assessment(assessment_id, org_id)

    # Check max attempts
    attempt_count = await submission_repo.count_attempts(assessment_id, user_id, org_id)
    max_attempts = assessment.get("max_attempts", 3)
    if attempt_count >= max_attempts:
        raise ConflictError(f"Maximum attempts ({max_attempts}) reached")

    now = datetime.now(timezone.utc)

    # Create submission
    submission = await submission_repo.create({
        "organization_id": org_id,
        "assessment_id": assessment_id,
        "user_id": user_id,
        "attempt_number": attempt_count + 1,
        "started_at": now.isoformat(),
        "submitted_at": now.isoformat(),
    })

    # Grade each answer
    questions = await question_repo.list_by_assessment(assessment_id, org_id)
    question_map = {str(q["id"]): q for q in questions}

    total_points = 0.0
    earned_points = 0.0
    answer_records = []

    for ans in answers:
        q_id = str(ans["question_id"])
        question = question_map.get(q_id)
        if not question:
            continue

        points = question.get("points", 1.0)
        total_points += points

        is_correct, points_earned, feedback = await _grade_answer(question, ans["answer"], org_id, user_id)

        answer_records.append({
            "organization_id": org_id,
            "submission_id": submission["id"],
            "question_id": q_id,
            "answer": ans["answer"],
            "is_correct": is_correct,
            "points_earned": points_earned,
            "ai_feedback": feedback,
        })
        earned_points += points_earned

    # Save answers
    if answer_records:
        await answer_repo.create_batch(answer_records)

    # Update submission with scores
    score = (earned_points / total_points * 100) if total_points > 0 else 0
    passed = score >= assessment.get("passing_score", 70.0)

    await submission_repo.update(submission["id"], org_id, {
        "score": score,
        "total_points": total_points,
        "earned_points": earned_points,
        "passed": passed,
        "graded_at": now.isoformat(),
    })

    return {
        **submission,
        "score": score,
        "total_points": total_points,
        "earned_points": earned_points,
        "passed": passed,
    }


async def _grade_answer(question: dict, answer: Any, org_id: str, user_id: str) -> tuple[bool, float, str | None]:
    """Grade a single answer. Returns (is_correct, points_earned, feedback)."""
    q_type = question.get("type", "mcq")
    correct = question.get("correct_answer")
    points = question.get("points", 1.0)

    if q_type in ("mcq", "true_false"):
        is_correct = str(answer).strip().lower() == str(correct).strip().lower()
        return is_correct, points if is_correct else 0.0, question.get("explanation")

    elif q_type == "multi_select":
        if isinstance(answer, list) and isinstance(correct, list):
            is_correct = set(answer) == set(correct)
        else:
            is_correct = False
        return is_correct, points if is_correct else 0.0, question.get("explanation")

    elif q_type in ("short_answer", "essay", "coding"):
        # AI grading for open-ended questions
        return await _ai_grade(question, answer, org_id, user_id)

    return False, 0.0, None


async def _ai_grade(question: dict, answer: Any, org_id: str, user_id: str) -> tuple[bool, float, str]:
    """Use GPT-4o to grade an open-ended answer."""
    rubric = question.get("grading_rubric", "Grade based on accuracy and completeness.")
    points = question.get("points", 1.0)

    prompt = f"""Grade this student answer.

Question: {question.get('content', '')}
Correct Answer / Key Points: {question.get('correct_answer', '')}
Grading Rubric: {rubric}
Student Answer: {answer}

Return a JSON object:
{{"score_percentage": 0-100, "feedback": "explanation of score"}}

Return ONLY the JSON."""

    try:
        result = await chat_completion(
            messages=[{"role": "user", "content": prompt}],
            model="gpt-4o",
            temperature=0.3,
            max_tokens=512,
        )

        import json
        parsed = json.loads(result["content"])
        score_pct = parsed.get("score_percentage", 0)
        feedback = parsed.get("feedback", "")
        earned = points * (score_pct / 100)

        await ai_log_repo.log_decision(
            org_id=org_id,
            user_id=user_id,
            agent_type="grading",
            model="gpt-4o",
            decision={"question_id": question.get("id"), "score": score_pct},
            input_tokens=result.get("input_tokens", 0),
            output_tokens=result.get("output_tokens", 0),
            cost_usd=result.get("cost_usd", 0),
            latency_ms=result.get("latency_ms", 0),
        )

        return score_pct >= 70, earned, feedback

    except Exception as exc:
        logger.error("AI grading failed: %s", exc)
        return False, 0.0, "Grading error — please contact your instructor."


async def get_assessment_analytics(assessment_id: str, org_id: str) -> dict:
    """Compute analytics for an assessment."""
    submissions, total = await submission_repo.list_by_assessment(assessment_id, org_id, limit=1000)

    if not submissions:
        return {
            "assessment_id": assessment_id,
            "total_submissions": 0,
            "avg_score": 0,
            "pass_rate": 0,
            "avg_time_minutes": 0,
            "difficulty_index": 0,
        }

    scores = [s.get("score", 0) for s in submissions if s.get("score") is not None]
    passed = [s for s in submissions if s.get("passed")]
    times = [s.get("time_taken_minutes", 0) for s in submissions if s.get("time_taken_minutes")]

    avg_score = sum(scores) / len(scores) if scores else 0
    pass_rate = (len(passed) / len(submissions) * 100) if submissions else 0
    avg_time = sum(times) / len(times) if times else 0
    difficulty_index = 100 - avg_score  # Higher = harder

    return {
        "assessment_id": assessment_id,
        "total_submissions": len(submissions),
        "avg_score": round(avg_score, 1),
        "pass_rate": round(pass_rate, 1),
        "avg_time_minutes": round(avg_time, 1),
        "difficulty_index": round(difficulty_index, 1),
    }
