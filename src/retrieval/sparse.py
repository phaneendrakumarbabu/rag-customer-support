"""Sparse (BM25) retrieval."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from src.config import settings
from src.ingestion.chunkers import Chunk
from src.ingestion.index_builder import load_bm25

logger = logging.getLogger(__name__)


def sparse_search(
    query: str,
    top_k: int = settings.SPARSE_TOP_K,
    metadata_filters: Optional[Dict[str, Any]] = None,
) -> List[Tuple[Chunk, float]]:
    bm25, chunks = load_bm25()
    if bm25 is None or not chunks:
        logger.info("BM25 index missing. Triggering automatic index build...")
        try:
            from src.ingestion.index_builder import build_index
            build_index()
            bm25, chunks = load_bm25()
        except Exception as exc:
            logger.warning("Auto-build BM25 failed: %s", exc)
        if bm25 is None or not chunks:
            logger.warning("BM25 index not found — sparse search returns empty.")
            return []

    tokenized_query = query.lower().split()
    scores = bm25.get_scores(tokenized_query)

    scored: List[Tuple[Chunk, float]] = []
    for idx, score in enumerate(scores):
        if score <= 0:
            continue
        chunk = chunks[idx]

        # Metadata filter
        if metadata_filters:
            match = all(
                chunk.metadata.get(k) == v or getattr(chunk, k, None) == v
                for k, v in metadata_filters.items()
            )
            if not match:
                continue

        scored.append((chunk, float(score)))

    # Normalize BM25 scores to [0, 1] range for RRF comparability
    if scored:
        max_score = max(s for _, s in scored)
        if max_score > 0:
            scored = [(c, s / max_score) for c, s in scored]

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]
