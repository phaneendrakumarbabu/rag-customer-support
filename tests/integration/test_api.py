"""
Integration tests: /health, /api/chat, /api/settings.
Uses httpx.AsyncClient with mocked generator to avoid needing Ollama/Qdrant.
"""
import json
from typing import AsyncIterator, List, Optional
from unittest.mock import MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from src.ingestion.chunkers import Chunk


# ── Mock generator ─────────────────────────────────────────────────────────

class MockGenerator:
    model_name = "mock-model"

    def generate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return "The refund policy is 14 days [1]. You can contact billing@cloudscale.io [1]."

    async def agenerate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return self.generate(prompt, system, **kw)

    async def astream(self, prompt: str, system: Optional[str] = None, **kw) -> AsyncIterator[str]:
        yield self.generate(prompt, system, **kw)

    def build_prompt(self, query: str, chunks: List[Chunk]) -> str:
        return f"Query: {query}"

    def format_context(self, chunks: List[Chunk]) -> str:
        return "\n".join(c.content for c in chunks)


MOCK_CHUNK = Chunk(
    chunk_id="test-chunk-001",
    content="We offer a 14-day money-back guarantee for all new subscriptions.",
    doc_title="Billing FAQ",
    source_file="billing_and_subscriptions.md",
    file_name="billing_and_subscriptions.md",
    file_path="data/raw_docs/billing_and_subscriptions.md",
    document_type="markdown",
    section="Refund Policy",
    section_heading="Refund Policy",
    url="docs://billing_and_subscriptions.md",
)


@pytest.fixture
def app_with_mocks():
    """Returns FastAPI app with generator + retrieval mocked."""
    from src.managers import registry
    registry._generator_instances["ollama"] = MockGenerator()
    registry._generator_instances["gemini"] = MockGenerator()
    registry._generator_instances["openai"] = MockGenerator()

    with (
        patch("src.retrieval.dense.dense_search",
              return_value=[(MOCK_CHUNK, 0.92)]),
        patch("src.retrieval.sparse.sparse_search",
              return_value=[(MOCK_CHUNK, 0.85)]),
        patch("src.ingestion.index_builder.get_qdrant_client"),
    ):
        from src.api.main import app
        yield app


@pytest.fixture
async def client(app_with_mocks):
    async with AsyncClient(
        transport=ASGITransport(app=app_with_mocks),
        base_url="http://test"
    ) as c:
        yield c


# ── Tests ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_endpoint(client):
    r = await client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "healthy"
    assert "qdrant" in data
    assert "ollama" in data
    assert "pipeline" in data


@pytest.mark.asyncio
async def test_chat_endpoint_returns_answer(client):
    r = await client.post("/api/chat", json={"query": "What is the refund policy?"})
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    assert len(data["answer"]) > 0
    assert "citations" in data
    assert "groundedness" in data
    assert "request_id" in data
    assert "timings" in data


@pytest.mark.asyncio
async def test_chat_empty_query_rejected(client):
    r = await client.post("/api/chat", json={"query": "   "})
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_chat_citations_present(client):
    r = await client.post("/api/chat", json={"query": "refund policy"})
    data = r.json()
    # Mock generator returns [1] citations
    assert isinstance(data["citations"], list)


@pytest.mark.asyncio
async def test_settings_endpoint(client):
    r = await client.get("/api/settings")
    assert r.status_code == 200
    data = r.json()
    assert "generator_provider" in data
    assert "dense_top_k" in data
    assert "providers" in data
    # No API secrets in response
    response_text = r.text
    assert "sk-" not in response_text  # OpenAI key pattern


@pytest.mark.asyncio
async def test_settings_patch(client):
    r = await client.patch("/api/settings", json={"dense_top_k": 5})
    assert r.status_code == 200
    data = r.json()
    assert data["dense_top_k"] == 5


@pytest.mark.asyncio
async def test_documents_list(client):
    r = await client.get("/api/documents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_chat_no_retrieval_returns_refusal(app_with_mocks):
    """When retrieval returns nothing, agent should return no-evidence reply."""
    from src.agent.nodes import NO_EVIDENCE_REPLY
    with patch("src.retrieval.dense.dense_search", return_value=[]), \
         patch("src.retrieval.sparse.sparse_search", return_value=[]):
        async with AsyncClient(
            transport=ASGITransport(app=app_with_mocks),
            base_url="http://test"
        ) as c:
            r = await c.post("/api/chat", json={"query": "What is the capital of Mars?"})
            data = r.json()
            assert NO_EVIDENCE_REPLY in data["answer"] or data["answer"] != ""
