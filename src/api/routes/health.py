"""Multi-tiered system health check routes."""
from __future__ import annotations

import time
from typing import Any, Dict

import httpx
from fastapi import APIRouter

from src.api.schemas import HealthResponse
from src.config import settings
from src.ingestion.embedder import get_cache
from src.ingestion.index_builder import get_bm25_chunk_count
from src.managers import registry

router = APIRouter()

_start_time = time.time()


@router.get("/health", tags=["health"])
async def fast_health_check() -> Dict[str, Any]:
    """Lightweight liveness check (HTTP 200 OK, zero I/O)."""
    return {
        "status": "healthy",
        "uptime_seconds": round(time.time() - _start_time, 1),
    }


async def _perform_health_check() -> HealthResponse:
    """Perform non-blocking async dependency health checks with 2.0s timeouts."""
    qdrant_status = "ok"
    try:
        async with httpx.AsyncClient(timeout=2.0) as http:
            r = await http.get(f"{settings.QDRANT_URL}/collections")
            if r.status_code == 200:
                qdrant_status = "ok"
            else:
                qdrant_status = f"http_{r.status_code}"
    except Exception as exc:
        if settings.QDRANT_FALLBACK_MEMORY:
            qdrant_status = "ok (in-memory)"
        else:
            qdrant_status = f"unreachable: {exc}"

    ollama_status = "ok"
    try:
        async with httpx.AsyncClient(timeout=2.0) as http:
            r = await http.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            if r.status_code != 200:
                ollama_status = f"http_{r.status_code}"
    except Exception as exc:
        ollama_status = f"unreachable: {exc}"

    gemini_status = "configured" if settings.gemini_configured else "not_configured"

    try:
        cache_size = get_cache().size()
    except Exception:
        cache_size = -1

    bm25_size = get_bm25_chunk_count()

    overall_status = "healthy"
    active_gen = registry.active_generator.lower()
    if not (qdrant_status == "ok" or qdrant_status.startswith("ok")):
        overall_status = "degraded"
    if active_gen == "ollama" and ollama_status != "ok":
        overall_status = "degraded"
    if active_gen == "gemini" and gemini_status != "configured":
        overall_status = "degraded"

    return HealthResponse(
        status=overall_status,
        qdrant=qdrant_status,
        ollama=ollama_status,
        gemini=gemini_status,
        embedding_cache_size=cache_size,
        bm25_chunks=bm25_size,
        uptime_seconds=round(time.time() - _start_time, 1),
        pipeline=registry.get_pipeline_config(),
        active_generator=registry.active_generator,
        active_embedder=registry.active_embedder,
    )


@router.get("/api/health", response_model=HealthResponse, tags=["health"])
async def api_health_check() -> HealthResponse:
    """Standard dependency health check."""
    return await _perform_health_check()


@router.get("/api/health/detailed", response_model=HealthResponse, tags=["health"])
@router.get("/health/detailed", response_model=HealthResponse, tags=["health"])
async def detailed_health_check() -> HealthResponse:
    """Detailed health check including pipeline info and cache metrics."""
    return await _perform_health_check()
