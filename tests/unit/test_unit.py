"""
Unit tests: chunkers, BM25, RRF, citations, embedding cache, managers, config.
All tests run without any external service (Ollama, Qdrant, cloud APIs).
"""
import json
import os
import pickle
import re
import tempfile
import uuid

import pytest


# ── Config defaults ─────────────────────────────────────────────────────────

def test_config_defaults():
    from src.config import Settings
    s = Settings()
    assert s.DENSE_TOP_K == 10
    assert s.SPARSE_TOP_K == 10
    assert s.FINAL_TOP_K == 6
    assert s.RRF_K == 60
    assert s.MIN_RELEVANCE_SCORE == 0.15
    assert s.MAX_AGENT_RETRIES == 2
    assert s.QDRANT_FALLBACK_MEMORY is True


def test_config_cors_origins():
    from src.config import Settings
    s = Settings(CORS_ORIGINS="http://localhost:3000,http://localhost:5173")
    assert "http://localhost:3000" in s.cors_origins_list
    assert "http://localhost:5173" in s.cors_origins_list


# ── Manager registry ─────────────────────────────────────────────────────────

def test_registry_register_and_get():
    from src.managers import ManagerRegistry

    reg = ManagerRegistry()

    class DummyReader:
        def load_data(self, path): return []

    reg.register_reader("dummy", DummyReader)
    r = reg.get_reader("dummy")
    assert isinstance(r, DummyReader)


def test_registry_unknown_raises():
    from src.managers import ManagerRegistry
    reg = ManagerRegistry()
    with pytest.raises(ValueError, match="not registered"):
        reg.get_reader("nonexistent")


def test_registry_set_active_provider():
    from src.managers import ManagerRegistry

    class R1:
        pass
    class R2:
        pass

    reg = ManagerRegistry()
    reg.register_reader("r1", R1)
    reg.register_reader("r2", R2)
    reg.set_active_providers(reader="r2")
    assert reg.active_reader == "r2"


def test_registry_invalid_provider_raises():
    from src.managers import ManagerRegistry
    reg = ManagerRegistry()
    with pytest.raises(ValueError):
        reg.set_active_providers(reader="does_not_exist")


# ── Chunkers ────────────────────────────────────────────────────────────────

def _make_doc(content: str, source: str = "test.md"):
    from src.ingestion.loaders import Document
    return Document(
        content=content,
        title="Test",
        source_file=source,
        file_name=source,
        file_path=f"data/raw_docs/{source}",
        document_type="markdown",
        url=f"docs://{source}",
    )


def test_sentence_chunker_produces_chunks():
    from src.ingestion.chunkers import SentenceChunker
    doc = _make_doc("Hello world. This is a test. " * 100)
    chunker = SentenceChunker(chunk_size=50, overlap=10)
    chunks = chunker.split_documents([doc])
    assert len(chunks) > 1


def test_sentence_chunker_metadata():
    from src.ingestion.chunkers import SentenceChunker
    doc = _make_doc("## Security\nUse 2FA always. " * 5)
    chunker = SentenceChunker(chunk_size=200, overlap=20)
    chunks = chunker.split_documents([doc])
    assert all(c.source_file == "test.md" for c in chunks)
    assert all(c.chunk_id for c in chunks)


def test_sentence_chunker_unique_chunk_ids():
    from src.ingestion.chunkers import SentenceChunker
    doc = _make_doc("Sentence one. Sentence two. " * 20)
    chunker = SentenceChunker(chunk_size=10, overlap=2)
    chunks = chunker.split_documents([doc])
    ids = [c.chunk_id for c in chunks]
    assert len(ids) == len(set(ids)), "Duplicate chunk IDs found"


def test_markdown_chunker_sections():
    from src.ingestion.chunkers import MarkdownChunker
    content = """# Title

## Section One
Content of section one.

## Section Two
Content of section two.
"""
    doc = _make_doc(content)
    chunker = MarkdownChunker()
    chunks = chunker.split_documents([doc])
    headings = [c.section_heading for c in chunks]
    assert any("Section One" in h or "Title" in h for h in headings)


def test_markdown_chunker_spec_metadata():
    from src.ingestion.chunkers import MarkdownChunker, Chunk
    doc = _make_doc("# Doc\n## Billing\nContent here.")
    chunks = MarkdownChunker().split_documents([doc])
    for c in chunks:
        assert isinstance(c, Chunk)
        assert c.source_file == "test.md"
        assert c.file_name == "test.md"


# ── Embedding cache ──────────────────────────────────────────────────────────

def test_embedding_cache_set_get():
    from src.ingestion.embedder import EmbeddingCache
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
        f.close()
    try:
        cache = EmbeddingCache(db_path=db_path)
        vec = [0.1, 0.2, 0.3]
        cache.set("hf", "all-MiniLM-L6-v2", "hello world", vec)
        result = cache.get("hf", "all-MiniLM-L6-v2", "hello world")
        assert result == vec
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_embedding_cache_miss():
    from src.ingestion.embedder import EmbeddingCache
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
        f.close()
    try:
        cache = EmbeddingCache(db_path=db_path)
        assert cache.get("hf", "model", "not_cached") is None
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_embedding_cache_size():
    from src.ingestion.embedder import EmbeddingCache
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
        f.close()
    try:
        cache = EmbeddingCache(db_path=db_path)
        assert cache.size() == 0
        cache.set("hf", "m", "text1", [0.1])
        cache.set("hf", "m", "text2", [0.2])
        assert cache.size() == 2
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_embedding_cache_different_providers():
    from src.ingestion.embedder import EmbeddingCache
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
        f.close()
    try:
        cache = EmbeddingCache(db_path=db_path)
        cache.set("hf", "model", "text", [0.1, 0.2])
        cache.set("openai", "model", "text", [0.9, 0.8])
        assert cache.get("hf", "model", "text") == [0.1, 0.2]
        assert cache.get("openai", "model", "text") == [0.9, 0.8]
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


# ── RRF fusion ───────────────────────────────────────────────────────────────

def _make_chunk(chunk_id: str) -> "Chunk":
    from src.ingestion.chunkers import Chunk
    return Chunk(
        chunk_id=chunk_id,
        content=f"Content of {chunk_id}",
        doc_title="Test Doc",
        source_file="test.md",
    )


def test_rrf_basic_fusion():
    from src.retrieval.fusion import reciprocal_rank_fusion
    c1, c2, c3 = _make_chunk("c1"), _make_chunk("c2"), _make_chunk("c3")
    dense = [(c1, 0.9), (c2, 0.7), (c3, 0.5)]
    sparse = [(c2, 1.0), (c1, 0.8)]
    result = reciprocal_rank_fusion([dense, sparse], k=60, top_k=3)
    # c1 and c2 appear in both lists — should rank higher than c3
    ids = [c.chunk_id for c, _ in result]
    assert "c1" in ids and "c2" in ids


def test_rrf_deduplicates_chunks():
    from src.retrieval.fusion import reciprocal_rank_fusion
    c = _make_chunk("shared")
    result = reciprocal_rank_fusion(
        [[(c, 0.9)], [(c, 0.8)]],
        k=60, top_k=5
    )
    ids = [ch.chunk_id for ch, _ in result]
    assert ids.count("shared") == 1


def test_rrf_score_formula():
    from src.retrieval.fusion import reciprocal_rank_fusion
    c = _make_chunk("only")
    result = reciprocal_rank_fusion([[(c, 0.5)]], k=60, top_k=1)
    assert len(result) == 1
    _, score = result[0]
    assert score == 1.0  # normalized to 1.0 for #1 item


def test_rrf_top_k_limit():
    from src.retrieval.fusion import reciprocal_rank_fusion
    chunks = [(_make_chunk(f"c{i}"), 1.0 - i * 0.1) for i in range(10)]
    result = reciprocal_rank_fusion([chunks], k=60, top_k=3)
    assert len(result) == 3


# ── Citation formatter ───────────────────────────────────────────────────────

def test_citation_formatter_extracts_used_only():
    """format_citations_node only includes citations actually referenced in text."""
    from src.agent.nodes import format_citations_node

    chunk_a = _make_chunk("chunk_a")
    chunk_a.doc_title = "Doc A"
    chunk_b = _make_chunk("chunk_b")
    chunk_b.doc_title = "Doc B"

    state = {
        "original_query": "test",
        "draft_answer": "The answer is [1]. See also [1].",
        "selected_context": [
            {"chunk": chunk_a.model_dump(), "score": 0.8},
            {"chunk": chunk_b.model_dump(), "score": 0.6},
        ],
        "final_answer": "",
        "citations": [],
        "groundedness": {},
        "rewritten_query": "", "intent": "", "entities": [], "keywords": [],
        "dense_results": [], "sparse_results": [], "fused_results": [],
        "retry_count": 0, "timings": {}, "errors": [], "provider_meta": {},
    }
    result = format_citations_node(state)  # type: ignore[arg-type]
    citations = result["citations"]
    # Only [1] used → only one citation
    assert len(citations) == 1
    assert citations[0]["citation_number"] == 1


def test_citation_formatter_no_evidence_skips():
    from src.agent.nodes import format_citations_node, NO_EVIDENCE_REPLY

    state = {
        "original_query": "test",
        "draft_answer": NO_EVIDENCE_REPLY,
        "selected_context": [],
        "final_answer": "", "citations": [], "groundedness": {},
        "rewritten_query": "", "intent": "", "entities": [], "keywords": [],
        "dense_results": [], "sparse_results": [], "fused_results": [],
        "retry_count": 0, "timings": {}, "errors": [], "provider_meta": {},
    }
    result = format_citations_node(state)  # type: ignore[arg-type]
    assert result["citations"] == []


# ── Evaluation metrics ───────────────────────────────────────────────────────

def test_token_overlap_score_exact():
    from src.evaluation.metrics import token_overlap_score
    assert token_overlap_score("the cat sat on the mat", "the cat sat on the mat") == 1.0


def test_token_overlap_score_partial():
    from src.evaluation.metrics import token_overlap_score
    score = token_overlap_score("cat sat", "the cat sat on the mat")
    assert 0 < score < 1.0


def test_is_refusal_detection():
    from src.evaluation.metrics import is_refusal
    assert is_refusal("I couldn't find enough information in the available documentation")
    assert not is_refusal("The refund policy allows 14 days.")


def test_citation_presence_with_marker():
    from src.evaluation.metrics import citation_presence_score
    assert citation_presence_score("The answer is [1].") == 1.0
    assert citation_presence_score("No citations here.") == 0.0


def test_compute_metrics_refusal_match():
    from src.evaluation.metrics import compute_metrics
    no_info = "I couldn't find enough information in the available documentation to answer that confidently."
    m = compute_metrics(
        answer=no_info, question="What is X?", ground_truth=no_info,
        expected_sources=[], retrieved_sources=[], cited_sources=[],
        is_grounded=True, groundedness_score=1.0,
    )
    assert m["faithfulness"] == 1.0
    assert m["answer_relevancy"] == 1.0
    assert m["passed"] is True


def test_compute_metrics_refusal_mismatch():
    from src.evaluation.metrics import compute_metrics
    no_info = "I couldn't find enough information in the available documentation to answer that confidently."
    m = compute_metrics(
        answer=no_info, question="What is billing?", ground_truth="Billing is $99/month.",
        expected_sources=["billing.md"], retrieved_sources=[], cited_sources=[],
        is_grounded=False, groundedness_score=0.0,
    )
    assert m["answer_relevancy"] == 0.0
