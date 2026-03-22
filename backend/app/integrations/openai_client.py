"""OpenAI API wrapper with cost tracking and model selection."""

from __future__ import annotations

import logging
import time
from typing import Any, AsyncIterator

from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_openai_client: AsyncOpenAI | None = None


def get_openai_client() -> AsyncOpenAI:
    """Return the async OpenAI client."""
    global _openai_client
    if _openai_client is None:
        settings = get_settings()
        _openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai_client


async def init_openai() -> None:
    """Initialize OpenAI client at startup."""
    get_openai_client()
    logger.info("OpenAI client initialized")


async def check_openai_health() -> dict[str, Any]:
    """Check OpenAI connectivity with a minimal call."""
    try:
        client = get_openai_client()
        start = time.perf_counter()
        await client.models.list()
        latency = round((time.perf_counter() - start) * 1000)
        return {"status": "healthy", "latency_ms": latency}
    except Exception as exc:
        logger.error("OpenAI health check failed: %s", exc)
        return {"status": "unhealthy", "error": str(exc)}


# --- Cost estimation (USD) ---

MODEL_COSTS = {
    "gpt-4o": {"input": 0.005 / 1000, "output": 0.015 / 1000},
    "gpt-4o-mini": {"input": 0.00015 / 1000, "output": 0.0006 / 1000},
    "text-embedding-3-small": {"input": 0.00002 / 1000, "output": 0.0},
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost in USD for a given model and token counts."""
    costs = MODEL_COSTS.get(model, MODEL_COSTS["gpt-4o"])
    return (input_tokens * costs["input"]) + (output_tokens * costs["output"])


# --- Completion ---

async def chat_completion(
    messages: list[dict[str, str]],
    model: str = "gpt-4o",
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> dict[str, Any]:
    """Non-streaming chat completion with cost tracking."""
    client = get_openai_client()
    start = time.perf_counter()

    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )

    latency_ms = round((time.perf_counter() - start) * 1000)
    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0
    cost = estimate_cost(model, input_tokens, output_tokens)

    content = response.choices[0].message.content if response.choices else ""

    return {
        "content": content,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": cost,
        "latency_ms": latency_ms,
    }


async def chat_completion_stream(
    messages: list[dict[str, str]],
    model: str = "gpt-4o",
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> AsyncIterator[str]:
    """Streaming chat completion. Yields content chunks."""
    client = get_openai_client()

    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )

    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


# --- Embeddings ---

async def create_embedding(text: str, model: str = "text-embedding-3-small") -> list[float]:
    """Create a single embedding vector."""
    client = get_openai_client()
    response = await client.embeddings.create(model=model, input=text)
    return response.data[0].embedding


async def create_embeddings_batch(
    texts: list[str], model: str = "text-embedding-3-small"
) -> list[list[float]]:
    """Create embeddings for a batch of texts."""
    client = get_openai_client()
    response = await client.embeddings.create(model=model, input=texts)
    return [item.embedding for item in sorted(response.data, key=lambda x: x.index)]
