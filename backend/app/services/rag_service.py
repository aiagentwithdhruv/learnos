"""RAG service — embedding, retrieval, context assembly for AI tutor."""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.openai_client import create_embedding
from app.repositories.lesson_repo import LessonContentRepository

logger = logging.getLogger(__name__)

content_repo = LessonContentRepository()

# Maximum context tokens to assemble for the tutor
MAX_CONTEXT_CHUNKS = 5
MAX_CONTEXT_CHARS = 8000


async def retrieve_context(
    query: str,
    org_id: str,
    course_id: str | None = None,
    lesson_id: str | None = None,
    limit: int = MAX_CONTEXT_CHUNKS,
) -> list[dict[str, Any]]:
    """Retrieve relevant content chunks for a query using vector similarity."""
    # Generate query embedding
    query_embedding = await create_embedding(query)

    # Search for similar content chunks
    chunks = await content_repo.search_similar(
        org_id=org_id,
        query_embedding=query_embedding,
        course_id=course_id,
        lesson_id=lesson_id,
        limit=limit,
    )

    return chunks


def assemble_context(chunks: list[dict], max_chars: int = MAX_CONTEXT_CHARS) -> str:
    """Assemble retrieved chunks into a context string for the LLM."""
    if not chunks:
        return ""

    context_parts = []
    total_chars = 0

    for chunk in chunks:
        content = chunk.get("content", "")
        source = chunk.get("metadata", {}).get("source", "unknown")
        chunk_text = f"[Source: {source}]\n{content}\n"

        if total_chars + len(chunk_text) > max_chars:
            break

        context_parts.append(chunk_text)
        total_chars += len(chunk_text)

    return "\n---\n".join(context_parts)


def build_citations(chunks: list[dict]) -> list[dict[str, Any]]:
    """Build citation objects from retrieved chunks."""
    citations = []
    for chunk in chunks:
        citations.append({
            "chunk_id": chunk.get("id", ""),
            "source": chunk.get("metadata", {}).get("source", "Course Material"),
            "snippet": chunk.get("content", "")[:200],
            "lesson_id": chunk.get("lesson_id"),
        })
    return citations


async def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Split text into overlapping chunks for embedding."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        # Try to break at a sentence boundary
        if end < len(text):
            last_period = chunk.rfind(". ")
            last_newline = chunk.rfind("\n")
            break_point = max(last_period, last_newline)
            if break_point > chunk_size * 0.5:
                chunk = chunk[: break_point + 1]
                end = start + break_point + 1

        chunks.append(chunk.strip())
        start = end - overlap

    return chunks


async def ingest_text_content(
    lesson_id: str,
    course_id: str,
    org_id: str,
    text: str,
    metadata: dict | None = None,
) -> int:
    """Chunk and embed text content for a lesson. Returns chunk count."""
    from app.integrations.openai_client import create_embeddings_batch

    chunks = await chunk_text(text)
    if not chunks:
        return 0

    # Batch embed
    embeddings = await create_embeddings_batch(chunks)

    # Store chunks with embeddings
    records = []
    for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        records.append({
            "organization_id": org_id,
            "lesson_id": lesson_id,
            "course_id": course_id,
            "content": chunk,
            "embedding": embedding,
            "chunk_index": idx,
            "metadata": metadata or {},
            "status": "ready",
        })

    for record in records:
        await content_repo.create(record)

    logger.info("Ingested %d chunks for lesson %s", len(records), lesson_id)
    return len(records)
