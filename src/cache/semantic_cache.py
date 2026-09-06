"""
Semantic Query Cache — matches incoming queries against cached Q&A pairs
using cosine similarity on embeddings (>0.90 threshold).
"""
from __future__ import annotations

import math
import time
import logging
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


def _cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


class SemanticCacheEntry:
    def __init__(self, query: str, vector: List[float], response: Dict[str, Any]):
        self.query = query
        self.vector = vector
        self.response = response
        self.created_at = time.time()


class SemanticCache:
    """In-memory semantic cache for high-frequency or semantically similar queries."""

    def __init__(self, similarity_threshold: float = 0.90, max_entries: int = 200):
        self.threshold = similarity_threshold
        self.max_entries = max_entries
        self.entries: List[SemanticCacheEntry] = []

    def get(self, query: str, query_vector: List[float]) -> Optional[Dict[str, Any]]:
        if not query_vector:
            return None

        best_score = 0.0
        best_entry: Optional[SemanticCacheEntry] = None

        for entry in self.entries:
            sim = _cosine_similarity(query_vector, entry.vector)
            if sim > best_score:
                best_score = sim
                best_entry = entry

        if best_entry and best_score >= self.threshold:
            logger.info("SemanticCache HIT score=%.4f query='%s' matched_cache='%s'", best_score, query[:60], best_entry.query[:60])
            res = dict(best_entry.response)
            res["timings"] = dict(res.get("timings", {}))
            res["timings"]["cached"] = True
            res["timings"]["semantic_cache_score"] = round(best_score, 4)
            return res

        return None

    def put(self, query: str, query_vector: List[float], response: Dict[str, Any]) -> None:
        if not query_vector or not query.strip():
            return

        # Evict oldest entry if max capacity reached
        if len(self.entries) >= self.max_entries:
            self.entries.pop(0)

        entry = SemanticCacheEntry(query=query, vector=query_vector, response=response)
        self.entries.append(entry)
        logger.info("SemanticCache PUT query='%s' (total cached=%d)", query[:60], len(self.entries))


_cache_instance: Optional[SemanticCache] = None


def get_semantic_cache() -> SemanticCache:
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = SemanticCache()
    return _cache_instance
