"""
Reciprocal Rank Fusion (RRF) — fuses multiple ranked result lists.
k=60 default (per spec).  Deduplicates by chunk_id; tie-breaks by source order.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from src.config import settings
from src.ingestion.chunkers import Chunk


def reciprocal_rank_fusion(
    results_list: List[List[Tuple[Chunk, float]]],
    k: int = settings.RRF_K,
    top_k: int = settings.FINAL_TOP_K,
) -> List[Tuple[Chunk, float]]:
    """
    Args:
        results_list: List of ranked (Chunk, score) lists from each retriever.
        k:            RRF constant (default 60).
        top_k:        Maximum results to return.

    Returns:
        Fused list of (Chunk, rrf_score) sorted descending by RRF score.
    """
    rrf_scores: Dict[str, float] = {}
    chunk_map: Dict[str, Chunk] = {}
    # Track insertion order for tie-breaking
    insertion_order: Dict[str, int] = {}
    counter = 0

    for results in results_list:
        for rank, (chunk, _) in enumerate(results, start=1):
            cid = chunk.chunk_id
            if cid not in chunk_map:
                chunk_map[cid] = chunk
                rrf_scores[cid] = 0.0
                insertion_order[cid] = counter
                counter += 1
            rrf_scores[cid] += 1.0 / (k + rank)

    # Max possible score occurs if a chunk is #1 in all result lists
    non_empty_lists = [r for r in results_list if r]
    num_lists = len(non_empty_lists) if non_empty_lists else 1
    max_possible = num_lists / (k + 1.0)

    # Sort by RRF score desc, then insertion order asc for tie-breaking
    sorted_ids = sorted(
        rrf_scores.keys(),
        key=lambda cid: (-rrf_scores[cid], insertion_order[cid])
    )

    return [
        (chunk_map[cid], round(min(1.0, rrf_scores[cid] / max_possible), 4))
        for cid in sorted_ids[:top_k]
    ]
