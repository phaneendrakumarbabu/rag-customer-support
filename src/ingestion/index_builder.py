"""
Index builder — orchestrates Read → Chunk → Embed → Qdrant + BM25.
Run directly:  python -m src.ingestion.index_builder
"""
from __future__ import annotations

import logging
import os
import pickle
from pathlib import Path
from typing import List, Tuple

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from rank_bm25 import BM25Okapi

from src.config import settings
from src.managers import registry

# Ensure all implementations are registered
import src.ingestion.loaders      # noqa: F401
import src.ingestion.chunkers     # noqa: F401
import src.ingestion.embedder     # noqa: F401

from src.ingestion.chunkers import Chunk
from src.ingestion.loaders import Document

logger = logging.getLogger(__name__)

# ─── Qdrant client singleton ──────────────────────────────────────────────────

_qdrant_client: QdrantClient | None = None


def get_qdrant_client() -> QdrantClient:
    """Returns a QdrantClient. Falls back to :memory: if server unreachable."""
    global _qdrant_client
    if _qdrant_client is not None:
        return _qdrant_client

    try:
        client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            timeout=3.0,
        )
        client.get_collections()
        logger.info("Connected to Qdrant at %s.", settings.QDRANT_URL)
        _qdrant_client = client
        return client
    except Exception as exc:
        if settings.QDRANT_FALLBACK_MEMORY:
            logger.warning(
                "Qdrant server unreachable (%s). Falling back to persistent local disk storage (%s).",
                exc,
                settings.QDRANT_STORAGE_PATH,
            )
            os.makedirs(settings.QDRANT_STORAGE_PATH, exist_ok=True)
            _qdrant_client = QdrantClient(path=settings.QDRANT_STORAGE_PATH)
            return _qdrant_client
        raise


def reset_qdrant_client() -> None:
    global _qdrant_client
    _qdrant_client = None


# ─── BM25 helpers ─────────────────────────────────────────────────────────────

def _bm25_path() -> str:
    path = settings.BM25_INDEX_PATH
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    return path


_bm25_index = None
_bm25_chunks: List[Chunk] = []
_bm25_loaded_mtime: float = 0.0


def save_bm25(chunks: List[Chunk]) -> None:
    global _bm25_index, _bm25_chunks, _bm25_loaded_mtime, _bm25_cache_mtime, _bm25_cache_count
    tokenized = [c.content.lower().split() for c in chunks]
    bm25 = BM25Okapi(tokenized)
    data = {"bm25": bm25, "chunks": [c.model_dump() for c in chunks]}
    with open(_bm25_path(), "wb") as f:
        pickle.dump(data, f)
    _bm25_index = bm25
    _bm25_chunks = chunks
    _bm25_loaded_mtime = os.path.getmtime(_bm25_path())
    _bm25_cache_mtime = _bm25_loaded_mtime
    _bm25_cache_count = len(chunks)
    logger.info("BM25 index saved → %s (%d chunks).", _bm25_path(), len(chunks))


def load_bm25():
    global _bm25_index, _bm25_chunks, _bm25_loaded_mtime
    path = _bm25_path()
    if not os.path.exists(path):
        return None, []
    mtime = os.path.getmtime(path)
    if _bm25_index is not None and mtime == _bm25_loaded_mtime:
        return _bm25_index, _bm25_chunks
    with open(path, "rb") as f:
        data = pickle.load(f)
    _bm25_index = data["bm25"]
    _bm25_chunks = [Chunk(**c) for c in data["chunks"]]
    _bm25_loaded_mtime = mtime
    return _bm25_index, _bm25_chunks


_bm25_cache_mtime: float = 0.0
_bm25_cache_count: int = -1


def get_bm25_chunk_count() -> int:
    global _bm25_cache_mtime, _bm25_cache_count
    path = _bm25_path()
    if not os.path.exists(path):
        return 0
    try:
        mtime = os.path.getmtime(path)
        if mtime != _bm25_cache_mtime:
            _, chunks = load_bm25()
            _bm25_cache_count = len(chunks)
            _bm25_cache_mtime = mtime
        return _bm25_cache_count
    except Exception:
        return -1



# ─── Main build ───────────────────────────────────────────────────────────────

def build_index(raw_docs_dir: str = settings.RAW_DOCS_DIR) -> Tuple[int, int]:
    """Read → Chunk → Embed → Qdrant + BM25.  Returns (doc_count, chunk_count)."""

    reader = registry.get_reader()
    chunker = registry.get_chunker()
    embedder = registry.get_embedder()

    # 1. Load
    logger.info("Loading documents from '%s' via %s…", raw_docs_dir, type(reader).__name__)
    documents: List[Document] = reader.load_data(raw_docs_dir)
    logger.info("Loaded %d document(s).", len(documents))

    if not documents:
        logger.warning("No documents loaded. Index is empty.")
        return 0, 0

    # 2. Chunk
    logger.info("Chunking via %s…", type(chunker).__name__)
    chunks: List[Chunk] = chunker.split_documents(documents)
    logger.info("Generated %d chunk(s).", len(chunks))

    if not chunks:
        logger.warning("No chunks produced. Aborting index build.")
        return len(documents), 0

    # 3. Embed
    logger.info("Generating embeddings via %s…", type(embedder).__name__)
    texts = [c.content for c in chunks]
    embeddings = embedder.embed(texts)
    vector_dim = len(embeddings[0])
    logger.info("Embeddings: dim=%d, count=%d.", vector_dim, len(embeddings))

    # 4. Qdrant upsert
    qdrant = get_qdrant_client()
    collection = settings.QDRANT_COLLECTION

    if qdrant.collection_exists(collection):
        qdrant.delete_collection(collection)

    qdrant.create_collection(
        collection_name=collection,
        vectors_config=VectorParams(size=vector_dim, distance=Distance.COSINE),
    )

    points = []
    for idx, (chunk, vector) in enumerate(zip(chunks, embeddings)):
        points.append(PointStruct(
            id=idx,
            vector=vector,
            payload={
                "chunk_id": chunk.chunk_id,
                "content": chunk.content,
                "doc_title": chunk.doc_title,
                "source_file": chunk.source_file,
                "file_name": chunk.file_name,
                "file_path": chunk.file_path,
                "document_type": chunk.document_type,
                "page": chunk.page,
                "section": chunk.section,
                "section_heading": chunk.section_heading,
                "heading": chunk.heading,
                "url": chunk.url,
                "metadata": chunk.metadata,
            }
        ))

    # Upload in batches of 100
    for i in range(0, len(points), 100):
        qdrant.upsert(collection_name=collection, points=points[i:i + 100])
    logger.info("Indexed %d points → Qdrant '%s'.", len(points), collection)

    # 5. BM25
    save_bm25(chunks)

    return len(documents), len(chunks)


if __name__ == "__main__":
    import structlog
    structlog.configure()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
    docs, cks = build_index()
    print(f"\n[OK] Ingestion complete: {docs} documents -> {cks} chunks indexed.")
