"""AI Tutor routes — conversations, completions, suggestions."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, require_student
from app.schemas.tutor import (
    ConversationCreateRequest,
    TutorCompletionRequest,
    TutorExplainRequest,
    TutorSuggestRequest,
)
from app.services import tutor_service

router = APIRouter(prefix="/tutor", tags=["AI Tutor"])


@router.post("/conversations")
async def create_conversation(
    body: ConversationCreateRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Create a new tutor conversation."""
    conv = await tutor_service.create_conversation(
        org_id=user.organization_id,
        user_id=user.user_id,
        course_id=str(body.course_id) if body.course_id else None,
        lesson_id=str(body.lesson_id) if body.lesson_id else None,
    )
    return {"data": conv, "message": "ok"}


@router.get("/conversations")
async def list_conversations(
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """List student's tutor conversations."""
    convs = await tutor_service.list_conversations(user.user_id, user.organization_id)
    return {"data": convs, "message": "ok"}


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get a conversation with messages."""
    result = await tutor_service.get_conversation_with_messages(
        conversation_id, user.organization_id
    )
    return {"data": result, "message": "ok"}


@router.post("/completions")
async def tutor_completion(
    body: TutorCompletionRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Synchronous tutor response (non-streaming fallback)."""
    result = await tutor_service.complete(
        conversation_id=str(body.conversation_id),
        content=body.content,
        user_id=user.user_id,
        org_id=user.organization_id,
        lesson_id=str(body.lesson_id) if body.lesson_id else None,
    )
    return {"data": result, "message": "ok"}


@router.post("/suggest")
async def tutor_suggest(
    body: TutorSuggestRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Get AI suggestion based on lesson context."""
    from app.services.rag_service import retrieve_context, assemble_context
    from app.integrations.openai_client import chat_completion

    chunks = await retrieve_context(
        body.topic or "key concepts",
        user.organization_id,
        lesson_id=str(body.lesson_id),
    )
    context = assemble_context(chunks)

    result = await chat_completion(
        messages=[
            {"role": "system", "content": f"Based on this lesson content, suggest 3 questions the student should explore:\n\n{context}"},
            {"role": "user", "content": body.topic or "What should I focus on?"},
        ],
        model="gpt-4o-mini",
        max_tokens=512,
    )
    return {"data": {"suggestions": result["content"]}, "message": "ok"}


@router.post("/explain")
async def tutor_explain(
    body: TutorExplainRequest,
    user: Annotated[CurrentUser, Depends(require_student)],
):
    """Explain a concept in simpler terms."""
    from app.integrations.openai_client import chat_completion

    result = await chat_completion(
        messages=[
            {"role": "system", "content": f"Explain the following concept at a {body.difficulty_level} level. Use analogies and simple language."},
            {"role": "user", "content": body.concept},
        ],
        model="gpt-4o",
        max_tokens=1024,
    )
    return {"data": {"explanation": result["content"]}, "message": "ok"}
