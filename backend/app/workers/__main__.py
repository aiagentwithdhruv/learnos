"""Worker entry point — runs ingestion worker and periodic batch jobs."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Run all workers."""
    from app.integrations.redis_client import init_redis
    from app.integrations.supabase_client import init_supabase
    from app.integrations.openai_client import init_openai

    await init_supabase()
    await init_redis()
    await init_openai()

    logger.info("Workers initialized")

    from app.workers.ingestion_worker import run_ingestion_worker

    # Run ingestion worker (blocking)
    await run_ingestion_worker()


if __name__ == "__main__":
    asyncio.run(main())
