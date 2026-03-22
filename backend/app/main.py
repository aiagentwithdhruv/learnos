"""FastAPI app entry with CORS, lifespan, routers, and exception handlers."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.exceptions import register_exception_handlers
from app.core.middleware import setup_middleware
from app.routes import (
    admin,
    analytics,
    assessments,
    auth,
    certificates,
    courses,
    health,
    knowledge_graph,
    learning_paths,
    lessons,
    notifications,
    progress,
    recommendations,
    tutor,
    video,
    websocket,
)

logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("Starting LearnOS backend...")

    # Initialize integrations
    from app.integrations.redis_client import init_redis, close_redis
    from app.integrations.supabase_client import init_supabase
    from app.integrations.openai_client import init_openai
    from app.integrations.s3_client import init_s3

    await init_supabase()
    await init_redis()
    await init_openai()
    await init_s3()

    logger.info("LearnOS backend ready")
    yield

    # Shutdown
    await close_redis()
    logger.info("LearnOS backend stopped")


app = FastAPI(
    title="LearnOS API",
    description="AI-Powered Personalized Learning OS",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)

# Middleware
setup_middleware(app)

# Exception handlers
register_exception_handlers(app)

# Routers — all under /api/v1
API_PREFIX = "/api/v1"

app.include_router(health.router, prefix=API_PREFIX)
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(courses.router, prefix=API_PREFIX)
app.include_router(lessons.router, prefix=API_PREFIX)
app.include_router(learning_paths.router, prefix=API_PREFIX)
app.include_router(tutor.router, prefix=API_PREFIX)
app.include_router(assessments.router, prefix=API_PREFIX)
app.include_router(recommendations.router, prefix=API_PREFIX)
app.include_router(progress.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(knowledge_graph.router, prefix=API_PREFIX)
app.include_router(video.router, prefix=API_PREFIX)
app.include_router(certificates.router, prefix=API_PREFIX)
app.include_router(notifications.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)
app.include_router(websocket.router, prefix=API_PREFIX)
