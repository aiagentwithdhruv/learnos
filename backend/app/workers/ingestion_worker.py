"""Content ingestion worker — parse, chunk, embed documents for RAG."""

from __future__ import annotations

import logging

from app.integrations.redis_client import dequeue
from app.services.rag_service import ingest_text_content

logger = logging.getLogger(__name__)


async def process_ingestion_job(job: dict) -> None:
    """Process a single ingestion job."""
    lesson_id = job.get("lesson_id")
    course_id = job.get("course_id")
    org_id = job.get("organization_id")
    content_type = job.get("content_type", "markdown")
    content = job.get("content", "")

    if not content or not lesson_id:
        logger.warning("Skipping ingestion job with missing data: %s", job)
        return

    logger.info("Processing ingestion for lesson %s", lesson_id)

    try:
        if content_type in ("markdown", "html"):
            chunk_count = await ingest_text_content(
                lesson_id=lesson_id,
                course_id=course_id,
                org_id=org_id,
                text=content,
                metadata=job.get("metadata", {}),
            )
            logger.info("Ingested %d chunks for lesson %s", chunk_count, lesson_id)

        elif content_type == "url":
            # In production: fetch URL content, parse, then ingest
            logger.info("URL ingestion not yet implemented for lesson %s", lesson_id)

        elif content_type == "file":
            # In production: download from S3, parse PDF/DOCX, then ingest
            logger.info("File ingestion not yet implemented for lesson %s", lesson_id)

    except Exception as exc:
        logger.error("Ingestion failed for lesson %s: %s", lesson_id, exc)
        # Update lesson_content status to 'failed'
        from app.integrations.supabase_client import get_service_client
        client = get_service_client()
        client.table("lesson_content").update({"status": "failed"}).eq("lesson_id", lesson_id).eq("organization_id", org_id).execute()


async def run_ingestion_worker() -> None:
    """Run the ingestion worker loop."""
    logger.info("Ingestion worker started")
    while True:
        job = await dequeue("ingestion", timeout=5)
        if job:
            await process_ingestion_job(job)
