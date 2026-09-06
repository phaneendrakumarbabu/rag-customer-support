"""
Reranker — drops chunks below MIN_RELEVANCE_SCORE threshold.
Returns List[Tuple[Chunk, float]] so callers retain scores for metadata.
"""
from __future__ import annotations

import logging
from typing import List, Tuple

from src.config import settings
from src.ingestion.chunkers import Chunk

logger = logging.getLogger(__name__)


class Reranker:
    def filter_and_rerank(
        self,
        query: str,
        chunks_with_scores: List[Tuple[Chunk, float]],
        min_score: float = settings.MIN_RELEVANCE_SCORE,
    ) -> List[Tuple[Chunk, float]]:
        filtered = [
            (chunk, score)
            for chunk, score in chunks_with_scores
            if score >= min_score
        ]
        if len(filtered) < len(chunks_with_scores):
            dropped = len(chunks_with_scores) - len(filtered)
            logger.debug(
                "Reranker dropped %d chunk(s) below min_score=%.3f.", dropped, min_score
            )
        return filtered
