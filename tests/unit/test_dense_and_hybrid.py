"""Unit & Integration tests for dense retrieval, BM25, and hybrid RRF fusion."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.chunkers import Chunk
from src.retrieval.dense import dense_search
from src.retrieval.sparse import sparse_search
from src.retrieval.fusion import reciprocal_rank_fusion
from src.retrieval.retriever_manager import HybridRetriever


def test_dense_search_point_parsing():
    """Test point response unwrapping and Chunk object creation."""
    mock_point = MagicMock()
    mock_point.id = "point-123"
    mock_point.score = 0.89
    mock_point.payload = {
        "chunk_id": "chunk-1",
        "content": "Test content for Qdrant integration",
        "doc_title": "Test Doc",
        "source_file": "test.md",
        "file_name": "test.md",
        "document_type": "markdown",
        "page": 1,
        "section": "Intro",
        "section_heading": "Introduction",
    }

    mock_response = MagicMock()
    mock_response.points = [mock_point]

    mock_client = MagicMock()
    mock_client.query_points.return_value = mock_response

    mock_embedder = MagicMock()
    mock_embedder.embed_query.return_value = [0.1] * 384

    with patch("src.retrieval.dense.get_qdrant_client", return_value=mock_client), \
         patch("src.managers.registry.get_embedder", return_value=mock_embedder):
        results = dense_search("test query")

    assert len(results) == 1
    chunk, score = results[0]
    assert score == pytest.approx(0.89)
    assert chunk.chunk_id == "chunk-1"
    assert chunk.content == "Test content for Qdrant integration"
    assert chunk.doc_title == "Test Doc"
    assert chunk.source_file == "test.md"


def test_dense_search_empty_on_exception():
    """Verify dense_search handles Qdrant exceptions gracefully without crashing."""
    mock_client = MagicMock()
    mock_client.query_points.side_effect = RuntimeError("Qdrant connection failed")

    mock_embedder = MagicMock()
    mock_embedder.embed_query.return_value = [0.1] * 384

    with patch("src.retrieval.dense.get_qdrant_client", return_value=mock_client), \
         patch("src.managers.registry.get_embedder", return_value=mock_embedder):
        results = dense_search("test query")

    assert results == []


def test_rrf_fusion():
    """Verify Reciprocal Rank Fusion combines dense and sparse search hits correctly."""
    chunk_a = Chunk(chunk_id="c1", content="Chunk A content", doc_title="A", source_file="a.md")
    chunk_b = Chunk(chunk_id="c2", content="Chunk B content", doc_title="B", source_file="b.md")

    dense_list = [(chunk_a, 0.9), (chunk_b, 0.7)]
    sparse_list = [(chunk_b, 12.5), (chunk_a, 8.2)]

    fused = reciprocal_rank_fusion([dense_list, sparse_list], k=60)
    assert len(fused) == 2
    fused_chunk_ids = [c.chunk_id for c, score in fused]
    assert "c1" in fused_chunk_ids
    assert "c2" in fused_chunk_ids


def test_hybrid_retriever_pipeline():
    """Verify HybridRetriever executes dense + sparse retrieval and fusion."""
    chunk_a = Chunk(chunk_id="c1", content="Webhook payload documentation", doc_title="Webhooks", source_file="webhooks.md")
    chunk_b = Chunk(chunk_id="c2", content="API authentication keys", doc_title="Auth", source_file="auth.md")

    with patch("src.retrieval.retriever_manager.dense_search", return_value=[(chunk_a, 0.95)]), \
         patch("src.retrieval.retriever_manager.sparse_search", return_value=[(chunk_b, 5.0)]):
        retriever = HybridRetriever()
        results = retriever.retrieve("webhook authentication")

    assert len(results) == 2
    assert any(c.chunk_id == "c1" for c, score in results)
    assert any(c.chunk_id == "c2" for c, score in results)
