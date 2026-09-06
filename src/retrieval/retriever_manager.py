"""
RetrieverManager — registers and exposes Retriever implementations.
Retrievers return List[Tuple[Chunk, float]] so callers have scores for inspector UI.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from src.config import settings
from src.ingestion.chunkers import Chunk
from src.managers import registry
from src.retrieval.dense import dense_search
from src.retrieval.fusion import reciprocal_rank_fusion
from src.retrieval.reranker import Reranker
from src.retrieval.sparse import sparse_search

logger = logging.getLogger(__name__)


class BaseRetriever:
    def retrieve(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[Chunk, float]]:
        raise NotImplementedError

    def retrieve_chunks(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Chunk]:
        """Convenience: strips scores."""
        return [chunk for chunk, _ in self.retrieve(query, top_k, filters)]


class HybridRetriever(BaseRetriever):
    def __init__(self) -> None:
        self.reranker = Reranker()

    def retrieve(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[Chunk, float]]:
        dense_results = dense_search(query, top_k=settings.DENSE_TOP_K, metadata_filters=filters)
        sparse_results = sparse_search(query, top_k=settings.SPARSE_TOP_K, metadata_filters=filters)

        fused = reciprocal_rank_fusion(
            [dense_results, sparse_results],
            k=settings.RRF_K,
            top_k=top_k * 3,        # pre-filter wider, reranker narrows
        )
        filtered = self.reranker.filter_and_rerank(query, fused)
        return filtered[:top_k]

    def retrieve_with_breakdown(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Full retrieval breakdown for the inspector UI."""
        dense_results = dense_search(query, top_k=settings.DENSE_TOP_K, metadata_filters=filters)
        sparse_results = sparse_search(query, top_k=settings.SPARSE_TOP_K, metadata_filters=filters)
        fused = reciprocal_rank_fusion(
            [dense_results, sparse_results], k=settings.RRF_K, top_k=top_k * 3
        )
        filtered = self.reranker.filter_and_rerank(query, fused)
        final = filtered[:top_k]
        return {
            "dense": [(c.model_dump(), s) for c, s in dense_results],
            "sparse": [(c.model_dump(), s) for c, s in sparse_results],
            "fused": [(c.model_dump(), s) for c, s in fused],
            "final": [(c.model_dump(), s) for c, s in final],
        }


class DenseRetriever(BaseRetriever):
    def retrieve(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[Chunk, float]]:
        return dense_search(query, top_k=top_k, metadata_filters=filters)


class SparseRetriever(BaseRetriever):
    def retrieve(
        self,
        query: str,
        top_k: int = settings.FINAL_TOP_K,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[Chunk, float]]:
        return sparse_search(query, top_k=top_k, metadata_filters=filters)


# Register implementations
registry.register_retriever("hybrid", HybridRetriever)
registry.register_retriever("dense", DenseRetriever)
registry.register_retriever("sparse", SparseRetriever)
