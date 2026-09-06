"""
Agent-level tests: query flows, retry logic, refusal, citation correctness.
All external services are mocked.
"""
import re
from typing import AsyncIterator, List, Optional
from unittest.mock import patch

import pytest

from src.ingestion.chunkers import Chunk


# ── Fixtures ─────────────────────────────────────────────────────────────────

def make_chunk(chunk_id: str = "c1", content: str = "CloudScale offers a 14-day money-back guarantee.") -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        content=content,
        doc_title="Billing FAQ",
        source_file="billing_and_subscriptions.md",
        file_name="billing_and_subscriptions.md",
        section_heading="Refund Policy",
        url="docs://billing.md",
    )


class CitingGenerator:
    model_name = "mock"
    def generate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return "The refund policy is 14 days [1]. Contact billing@cloudscale.io [1]."
    async def agenerate(self, *a, **kw): return self.generate(*a, **kw)
    async def astream(self, *a, **kw):
        yield self.generate(*a, **kw)
    def build_prompt(self, q, chunks): return q
    def format_context(self, chunks): return "ctx"


class NonCitingGenerator:
    model_name = "mock"
    def generate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return "The refund is 14 days."  # No [1]
    async def agenerate(self, *a, **kw): return self.generate(*a, **kw)
    async def astream(self, *a, **kw):
        yield self.generate(*a, **kw)
    def build_prompt(self, q, chunks): return q
    def format_context(self, chunks): return "ctx"


class GroundedJudge:
    model_name = "mock"
    def generate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return '{"passed": true, "score": 0.95, "unsupported_claims": [], "reason": "all supported"}'
    async def agenerate(self, *a, **kw): return self.generate(*a, **kw)
    async def astream(self, *a, **kw):
        yield self.generate(*a, **kw)
    def build_prompt(self, q, chunks): return q
    def format_context(self, chunks): return "ctx"


class FailJudge:
    model_name = "mock"
    def generate(self, prompt: str, system: Optional[str] = None, **kw) -> str:
        return '{"passed": false, "score": 0.3, "unsupported_claims": ["claim"], "reason": "not supported"}'
    async def agenerate(self, *a, **kw): return self.generate(*a, **kw)
    async def astream(self, *a, **kw):
        yield self.generate(*a, **kw)
    def build_prompt(self, q, chunks): return q
    def format_context(self, chunks): return "ctx"


MOCK_RETRIEVAL = [(make_chunk(), 0.92)]


# ── Tests ────────────────────────────────────────────────────────────────────

def _run(query: str):
    from src.agent.graph import run_agent
    return run_agent(query)


@pytest.fixture(autouse=True)
def mock_retrieval():
    from src.managers import registry
    registry.active_generator = "ollama"
    with (
        patch("src.retrieval.dense.dense_search", return_value=MOCK_RETRIEVAL),
        patch("src.retrieval.sparse.sparse_search", return_value=MOCK_RETRIEVAL),
    ):
        yield


def test_simple_query_returns_answer():
    from src.managers import registry
    registry._generator_instances["ollama"] = CitingGenerator()
    state = _run("What is the refund policy?")
    assert state["final_answer"] or state["draft_answer"]
    assert isinstance(state["citations"], list)


def test_simple_query_has_citations():
    from src.managers import registry
    registry._generator_instances["ollama"] = CitingGenerator()
    state = _run("What is the refund policy?")
    answer = state.get("final_answer") or state.get("draft_answer", "")
    assert re.search(r'\[\d+\]', answer), "Answer should contain citation markers"


def test_no_evidence_returns_refusal():
    from src.agent.nodes import NO_EVIDENCE_REPLY
    from src.managers import registry
    registry._generator_instances["ollama"] = CitingGenerator()
    with patch("src.retrieval.dense.dense_search", return_value=[]), \
         patch("src.retrieval.sparse.sparse_search", return_value=[]):
        state = _run("What is the GDP of Mars?")
    answer = state.get("final_answer") or state.get("draft_answer", "")
    assert NO_EVIDENCE_REPLY in answer


def test_groundedness_passed_state():
    from src.managers import registry
    registry._generator_instances["ollama"] = GroundedJudge()
    state = _run("Tell me about refund policy?")
    g = state.get("groundedness", {})
    # Grounded judge returns passed: true
    assert g.get("passed") is True


def test_retry_increments_count():
    """Agent should retry when groundedness fails and retry_count < max."""
    from src.managers import registry
    # First call fails groundedness; second pass (after retry)
    call_count = {"n": 0}
    class FlippingJudge:
        model_name = "mock"
        def generate(self, prompt, system=None, **kw):
            if "factual accuracy" in prompt or "grounded" in prompt.lower():
                call_count["n"] += 1
                if call_count["n"] == 1:
                    return '{"passed": false, "score": 0.3, "unsupported_claims": [], "reason": "bad"}'
                return '{"passed": true, "score": 0.95, "unsupported_claims": [], "reason": "ok"}'
            return "The refund policy is 14 days [1]."
        async def agenerate(self, *a, **kw): return self.generate(*a, **kw)
        async def astream(self, *a, **kw): yield self.generate(*a, **kw)
        def build_prompt(self, q, c): return q
        def format_context(self, c): return ""

    registry._generator_instances["ollama"] = FlippingJudge()
    state = _run("What is the refund?")
    assert state.get("retry_count", 0) >= 1


def test_citation_only_used_markers():
    """Citations list should only contain markers referenced in the answer."""
    from src.managers import registry
    registry._generator_instances["ollama"] = CitingGenerator()
    state = _run("refund policy?")
    answer = state.get("final_answer") or state.get("draft_answer", "")
    used = set(int(m) for m in re.findall(r'\[(\d+)\]', answer))
    citation_nums = set(c["citation_number"] for c in state.get("citations", []))
    assert citation_nums == used or citation_nums.issubset(used)


def test_timings_populated():
    from src.managers import registry
    registry._generator_instances["ollama"] = CitingGenerator()
    state = _run("billing info?")
    assert isinstance(state.get("timings"), dict)
    assert "retrieval_ms" in state.get("timings", {})
