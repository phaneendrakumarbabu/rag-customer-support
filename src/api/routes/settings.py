"""Settings routes — read pipeline config and patch retrieval/provider knobs."""
from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, HTTPException

from src.api.schemas import ProviderStatus, SettingsPatch, SettingsResponse
from src.config import settings
from src.managers import registry

logger = logging.getLogger(__name__)
router = APIRouter()

_ALLOWED_GENERATORS = {"ollama", "gemini"}
_ALLOWED_EMBEDDERS = {"huggingface", "ollama", "gemini"}


def _provider_statuses() -> List[ProviderStatus]:
    statuses = []

    generator_providers = [
        ("ollama", "LOCAL", settings.OLLAMA_GENERATOR_MODEL or settings.OLLAMA_MODEL),
        ("gemini", "CLOUD" if settings.gemini_configured else "NOT_CONFIGURED", settings.GEMINI_GENERATOR_MODEL),
    ]
    for name, status, model in generator_providers:
        statuses.append(ProviderStatus(
            name=f"generator:{name}",
            status=status,
            model=model,
            selected=(name.lower() == registry.active_generator.lower()),
        ))

    embedder_providers = [
        ("huggingface", "LOCAL", settings.HF_EMBEDDING_MODEL),
        ("ollama", "LOCAL", settings.OLLAMA_EMBEDDING_MODEL),
        ("gemini", "CLOUD" if settings.gemini_configured else "NOT_CONFIGURED", settings.GEMINI_EMBEDDING_MODEL),
    ]
    for name, status, model in embedder_providers:
        statuses.append(ProviderStatus(
            name=f"embedder:{name}",
            status=status,
            model=model,
            selected=(name.lower() == registry.active_embedder.lower()),
        ))

    return statuses


@router.get("/api/settings", response_model=SettingsResponse, tags=["settings"])
async def get_settings() -> SettingsResponse:
    return SettingsResponse(
        generator_provider=registry.active_generator,
        embedder_provider=registry.active_embedder,
        retriever_provider=registry.active_retriever,
        chunker_provider=registry.active_chunker,
        dense_top_k=settings.DENSE_TOP_K,
        sparse_top_k=settings.SPARSE_TOP_K,
        final_top_k=settings.FINAL_TOP_K,
        rrf_k=settings.RRF_K,
        min_relevance_score=settings.MIN_RELEVANCE_SCORE,
        max_agent_retries=settings.MAX_AGENT_RETRIES,
        groundedness_threshold=settings.GROUNDEDNESS_THRESHOLD,
        providers=_provider_statuses(),
        pipeline=registry.get_pipeline_config(),
    )


@router.patch("/api/settings", response_model=SettingsResponse, tags=["settings"])
async def patch_settings(patch: SettingsPatch) -> SettingsResponse:
    if patch.generator_provider:
        name = patch.generator_provider.lower()
        if name not in _ALLOWED_GENERATORS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported generator '{name}'. Use ollama or gemini.",
            )
        if name == "gemini" and not settings.gemini_configured:
            raise HTTPException(
                status_code=400,
                detail="Gemini is not configured. Set GEMINI_API_KEY in .env and restart the backend.",
            )
    if patch.embedder_provider:
        name = patch.embedder_provider.lower()
        if name not in _ALLOWED_EMBEDDERS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported embedder '{name}'. Use huggingface, ollama, or gemini.",
            )
        if name == "gemini" and not settings.gemini_configured:
            raise HTTPException(
                status_code=400,
                detail="Gemini is not configured. Set GEMINI_API_KEY in .env and restart the backend.",
            )

    try:
        registry.set_active_providers(
            generator=patch.generator_provider,
            embedder=patch.embedder_provider,
            retriever=patch.retriever_provider,
            chunker=patch.chunker_provider,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if patch.generator_provider:
        settings.GENERATOR_PROVIDER = patch.generator_provider
    if patch.embedder_provider:
        settings.EMBEDDER_PROVIDER = patch.embedder_provider
    if patch.retriever_provider:
        settings.RETRIEVER_PROVIDER = patch.retriever_provider
    if patch.chunker_provider:
        settings.CHUNKER_PROVIDER = patch.chunker_provider

    if patch.dense_top_k is not None:
        settings.DENSE_TOP_K = patch.dense_top_k
    if patch.sparse_top_k is not None:
        settings.SPARSE_TOP_K = patch.sparse_top_k
    if patch.final_top_k is not None:
        settings.FINAL_TOP_K = patch.final_top_k
    if patch.rrf_k is not None:
        settings.RRF_K = patch.rrf_k
    if patch.min_relevance_score is not None:
        settings.MIN_RELEVANCE_SCORE = patch.min_relevance_score

    logger.info("Settings patched: %s", patch.model_dump(exclude_none=True))
    return await get_settings()
