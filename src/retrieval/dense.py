"""Dense (Qdrant cosine) retrieval."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from qdrant_client.models import FieldCondition, Filter, MatchValue

from src.config import settings
from src.ingestion.chunkers import Chunk
from src.ingestion.index_builder import get_qdrant_client
from src.managers import registry

logger = logging.getLogger(__name__)


def dense_search(
    query: str,
    top_k: int = settings.DENSE_TOP_K,
    metadata_filters: Optional[Dict[str, Any]] = None,
) -> List[Tuple[Chunk, float]]:
    embedder = registry.get_embedder()
    query_vector = embedder.embed_query(query)

    client = get_qdrant_client()
    collection = settings.QDRANT_COLLECTION

    try:
        if not client.collection_exists(collection):
            logger.info("Collection '%s' missing. Initializing search index...", collection)
            from src.ingestion.index_builder import build_index
            build_index()
    except Exception as exc:
        logger.warning("Auto-build check failed: %s", exc)

    qdrant_filter = None
    if metadata_filters:
        conditions = [
            FieldCondition(key=k, match=MatchValue(value=v))
            for k, v in metadata_filters.items()
        ]
        qdrant_filter = Filter(must=conditions)

    try:
        if hasattr(client, "query_points"):
            response = client.query_points(
                collection_name=collection,
                query=query_vector,
                limit=top_k,
                query_filter=qdrant_filter,
                with_payload=True,
            )
            hits = getattr(response, "points", response)
        elif hasattr(client, "search"):
            hits = client.search(
                collection_name=collection,
                query_vector=query_vector,
                limit=top_k,
                query_filter=qdrant_filter,
                with_payload=True,
            )
        else:
            logger.error("QdrantClient has neither 'query_points' nor 'search' method.")
            hits = []
    except Exception as exc:
        logger.error("Dense search failed: %s", exc)
        return []

    results: List[Tuple[Chunk, float]] = []
    for hit in hits:
        hit_id = getattr(hit, "id", None)
        score = float(getattr(hit, "score", 0.0))
        p = getattr(hit, "payload", {}) or {}

        chunk = Chunk(
            chunk_id=p.get("chunk_id", str(hit_id) if hit_id is not None else ""),
            content=p.get("content", ""),
            doc_title=p.get("doc_title", "Unknown"),
            source_file=p.get("source_file", "unknown"),
            file_name=p.get("file_name", p.get("source_file", "")),
            file_path=p.get("file_path", ""),
            document_type=p.get("document_type", "unknown"),
            page=p.get("page", 0),
            section=p.get("section", "General"),
            section_heading=p.get("section_heading", "General"),
            heading=p.get("heading", ""),
            url=p.get("url"),
            metadata=p.get("metadata", {}),
        )
        results.append((chunk, score))

    return results

