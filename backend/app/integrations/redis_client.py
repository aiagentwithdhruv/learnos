"""Redis client for caching, queues, and rate limiting."""

from __future__ import annotations

import json
import logging
from typing import Any

import redis.asyncio as aioredis

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    """Return the Redis async client."""
    global _redis
    if _redis is None:
        settings = get_settings()
        _redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis


async def init_redis() -> None:
    """Initialize Redis connection at startup."""
    r = await get_redis()
    await r.ping()
    logger.info("Redis connection established")


async def close_redis() -> None:
    """Close Redis connection at shutdown."""
    global _redis
    if _redis:
        await _redis.close()
        _redis = None
        logger.info("Redis connection closed")


async def check_redis_health() -> dict[str, Any]:
    """Check Redis connectivity."""
    try:
        r = await get_redis()
        await r.ping()
        return {"status": "healthy", "latency_ms": 0}
    except Exception as exc:
        logger.error("Redis health check failed: %s", exc)
        return {"status": "unhealthy", "error": str(exc)}


# --- Cache helpers ---

async def cache_get(key: str) -> Any | None:
    """Get a cached JSON value."""
    r = await get_redis()
    val = await r.get(key)
    if val is None:
        return None
    try:
        return json.loads(val)
    except (json.JSONDecodeError, TypeError):
        return val


async def cache_set(key: str, value: Any, ttl_seconds: int = 3600) -> None:
    """Set a cached JSON value with TTL."""
    r = await get_redis()
    await r.set(key, json.dumps(value, default=str), ex=ttl_seconds)


async def cache_delete(key: str) -> None:
    """Delete a cached key."""
    r = await get_redis()
    await r.delete(key)


# --- Rate limiting ---

async def check_rate_limit(key: str, max_requests: int, window_seconds: int = 60) -> bool:
    """Return True if within rate limit, False if exceeded."""
    r = await get_redis()
    current = await r.get(key)
    if current is not None and int(current) >= max_requests:
        return False
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, window_seconds)
    await pipe.execute()
    return True


# --- Queue helpers ---

async def enqueue(queue_name: str, payload: dict) -> None:
    """Push a job onto a Redis queue."""
    r = await get_redis()
    await r.rpush(f"queue:{queue_name}", json.dumps(payload, default=str))


async def dequeue(queue_name: str, timeout: int = 0) -> dict | None:
    """Pop a job from a Redis queue (blocking)."""
    r = await get_redis()
    result = await r.blpop(f"queue:{queue_name}", timeout=timeout)
    if result is None:
        return None
    _, data = result
    return json.loads(data)
