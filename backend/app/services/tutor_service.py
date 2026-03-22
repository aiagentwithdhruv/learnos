"""AI Tutor service — RAG-powered Socratic tutoring with streaming."""

from __future__ import annotations

import json
import logging
import uuid
from typing import Any, AsyncIterator

from app.core.exceptions import AIError, NotFoundError, RateLimitError
from app.integrations.openai_client import chat_completion, chat_completion_stream, estimate_cost
from app.integrations.redis_client import cache_get, cache_set, check_rate_limit
from app.repositories.audit_repo import AIDecisionLogRepository
from app.services.rag_service import assemble_context, build_citations, retrieve_context

logger = logging.getLogger(__name__)

ai_log_repo = AIDecisionLogRepository()

TUTOR_SYSTEM_PROMPT = """You are an AI tutor for an online learning platform. Your role is to help students understand course material.

RULES:
1. Use the Socratic method — ask guiding questions instead of giving direct answers.
2. Ground your responses in the provided course material context. Cite sources.
3. If you're not confident about an answer (below 60% confidence), suggest the student ask their instructor.
4. Be encouraging but honest. If a student is struggling, break concepts into smaller steps.
5. Never fabricate information. If the context doesn't contain the answer, say so.
6. Keep responses concise (2-4 paragraphs max).
7. For code questions, explain the logic rather than giving complete solutions.

CONTEXT FROM COURSE MATERIALS:
{context}

CONVERSATION HISTORY:
{history}"""


class TutorConversationRepo:
    """Inline repo for tutor conversations and messages."""

    def __init__(self):
        from app.integrations.supabase_client import SupabaseRepository
        self._conv = SupabaseRepository("ai_tutor_conversations")
        self._msg = SupabaseRepository("ai_tutor_messages")

    async def create_conversation(self, org_id: str, user_id: str, course_id: str | None, lesson_id: str | None) -> dict:
        return await self._conv.create({
            "organization_id": org_id,
            "user_id": user_id,
            "course_id": course_id,
            "lesson_id": lesson_id,
        })

    async def get_conversation(self, conv_id: str, org_id: str) -> dict | None:
        return await self._conv.get_by_id(conv_id, org_id)

    async def list_conversations(self, user_id: str, org_id: str) -> list[dict]:
        result = self._conv.query().select("*").eq("user_id", user_id).eq("organization_id", org_id).order("created_at", desc=True).execute()
        return result.data or []

    async def get_messages(self, conv_id: str, org_id: str) -> list[dict]:
        result = self._msg.query().select("*").eq("conversation_id", conv_id).eq("organization_id", org_id).order("created_at").execute()
        return result.data or []

    async def save_message(self, data: dict) -> dict:
        return await self._msg.create(data)

    async def increment_message_count(self, conv_id: str, org_id: str) -> None:
        conv = await self.get_conversation(conv_id, org_id)
        if conv:
            count = conv.get("message_count", 0) + 1
            from datetime import datetime, timezone
            await self._conv.update(conv_id, org_id, {
                "message_count": count,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })


tutor_repo = TutorConversationRepo()


async def create_conversation(
    org_id: str, user_id: str, course_id: str | None = None, lesson_id: str | None = None
) -> dict:
    """Create a new tutor conversation."""
    return await tutor_repo.create_conversation(org_id, user_id, course_id, lesson_id)


async def list_conversations(user_id: str, org_id: str) -> list[dict]:
    """List a student's tutor conversations."""
    return await tutor_repo.list_conversations(user_id, org_id)


async def get_conversation_with_messages(conv_id: str, org_id: str) -> dict:
    """Get a conversation with all its messages."""
    conv = await tutor_repo.get_conversation(conv_id, org_id)
    if not conv:
        raise NotFoundError("Conversation", conv_id)
    messages = await tutor_repo.get_messages(conv_id, org_id)
    return {**conv, "messages": messages}


async def complete(
    conversation_id: str,
    content: str,
    user_id: str,
    org_id: str,
    lesson_id: str | None = None,
) -> dict[str, Any]:
    """Generate a synchronous tutor response (non-streaming fallback)."""
    # Rate limit check
    rate_key = f"tutor_rate:{user_id}"
    if not await check_rate_limit(rate_key, max_requests=10, window_seconds=60):
        raise RateLimitError("Too many tutor requests. Please wait a moment.")

    conv = await tutor_repo.get_conversation(conversation_id, org_id)
    if not conv:
        raise NotFoundError("Conversation", conversation_id)

    # Save the student message
    await tutor_repo.save_message({
        "organization_id": org_id,
        "conversation_id": conversation_id,
        "sender_type": "student",
        "content": content,
    })

    # Retrieve RAG context
    course_id = conv.get("course_id")
    effective_lesson = lesson_id or conv.get("lesson_id")
    chunks = await retrieve_context(content, org_id, course_id, effective_lesson)
    context = assemble_context(chunks)
    citations = build_citations(chunks)

    # Build conversation history
    messages = await tutor_repo.get_messages(conversation_id, org_id)
    history = _build_history(messages[-10:])  # Last 10 messages

    # Generate AI response
    system_prompt = TUTOR_SYSTEM_PROMPT.format(context=context or "No specific context available.", history=history)
    try:
        result = await chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content},
            ],
            model="gpt-4o",
            temperature=0.7,
            max_tokens=1024,
        )
    except Exception as exc:
        logger.error("AI tutor completion failed: %s", exc)
        raise AIError("AI tutor is temporarily unavailable")

    ai_content = result["content"]
    confidence = 0.85  # Would be computed from RAG relevance scores in production

    # Save AI message
    msg_id = str(uuid.uuid4())
    await tutor_repo.save_message({
        "id": msg_id,
        "organization_id": org_id,
        "conversation_id": conversation_id,
        "sender_type": "ai",
        "content": ai_content,
        "citations": citations,
        "confidence": confidence,
        "tokens_used": result.get("input_tokens", 0) + result.get("output_tokens", 0),
        "cost_usd": result.get("cost_usd", 0),
    })

    await tutor_repo.increment_message_count(conversation_id, org_id)

    # Audit log
    await ai_log_repo.log_decision(
        org_id=org_id,
        user_id=user_id,
        agent_type="tutor",
        model=result.get("model", "gpt-4o"),
        decision={"question": content[:200], "response_length": len(ai_content)},
        input_tokens=result.get("input_tokens", 0),
        output_tokens=result.get("output_tokens", 0),
        confidence=confidence,
        cost_usd=result.get("cost_usd", 0),
        latency_ms=result.get("latency_ms", 0),
    )

    return {
        "message_id": msg_id,
        "content": ai_content,
        "citations": citations,
        "confidence": confidence,
    }


async def stream_response(
    conversation_id: str,
    content: str,
    user_id: str,
    org_id: str,
    lesson_id: str | None = None,
) -> AsyncIterator[str]:
    """Stream a tutor response token by token for WebSocket delivery."""
    conv = await tutor_repo.get_conversation(conversation_id, org_id)
    if not conv:
        yield json.dumps({"type": "error", "content": "Conversation not found"})
        return

    # Save student message
    await tutor_repo.save_message({
        "organization_id": org_id,
        "conversation_id": conversation_id,
        "sender_type": "student",
        "content": content,
    })

    # RAG context
    course_id = conv.get("course_id")
    effective_lesson = lesson_id or conv.get("lesson_id")
    chunks = await retrieve_context(content, org_id, course_id, effective_lesson)
    context = assemble_context(chunks)
    citations = build_citations(chunks)

    messages = await tutor_repo.get_messages(conversation_id, org_id)
    history = _build_history(messages[-10:])

    system_prompt = TUTOR_SYSTEM_PROMPT.format(context=context or "No specific context available.", history=history)

    full_response = []
    try:
        async for token in chat_completion_stream(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content},
            ],
            model="gpt-4o",
            temperature=0.7,
            max_tokens=1024,
        ):
            full_response.append(token)
            yield json.dumps({"type": "token", "content": token})
    except Exception as exc:
        logger.error("Tutor stream failed: %s", exc)
        yield json.dumps({"type": "error", "content": "AI tutor error"})
        return

    ai_content = "".join(full_response)
    msg_id = str(uuid.uuid4())

    # Save AI message
    await tutor_repo.save_message({
        "id": msg_id,
        "organization_id": org_id,
        "conversation_id": conversation_id,
        "sender_type": "ai",
        "content": ai_content,
        "citations": citations,
        "confidence": 0.85,
    })

    await tutor_repo.increment_message_count(conversation_id, org_id)

    yield json.dumps({
        "type": "complete",
        "message_id": msg_id,
        "citations": citations,
        "confidence": 0.85,
    })


def _build_history(messages: list[dict]) -> str:
    """Build a conversation history string from message records."""
    if not messages:
        return "No previous messages."
    lines = []
    for msg in messages:
        role = "Student" if msg.get("sender_type") == "student" else "Tutor"
        lines.append(f"{role}: {msg.get('content', '')[:500]}")
    return "\n".join(lines)
