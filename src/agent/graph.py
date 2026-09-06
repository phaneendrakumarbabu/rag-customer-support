"""
LangGraph agent graph — assembles all nodes with conditional retry routing.
"""
from __future__ import annotations

import logging

from langgraph.graph import END, StateGraph

from src.agent.nodes import (
    analyze_query_node,
    format_citations_node,
    generate_answer_node,
    check_groundedness_node,
    hybrid_retrieve_node,
)
from src.agent.state import AgentState
from src.config import settings

logger = logging.getLogger(__name__)


# ─── Routing logic ────────────────────────────────────────────────────────────

def route_after_groundedness(state: AgentState) -> str:
    """
    After groundedness check:
    - If passed → format citations → END
    - If failed and retry_count < MAX_AGENT_RETRIES → retry generate
    - If failed and out of retries → format citations → END (with low score)
    """
    g = state.get("groundedness", {})
    passed = g.get("passed", True)
    retry_count = state.get("retry_count", 0)

    if passed or retry_count >= settings.MAX_AGENT_RETRIES:
        return "format_citations"
    return "retry_generate"


def increment_retry(state: AgentState) -> dict:
    """Increment retry counter before re-generating."""
    return {"retry_count": state.get("retry_count", 0) + 1}


# ─── Graph builder ────────────────────────────────────────────────────────────

def build_rag_graph() -> StateGraph:
    workflow = StateGraph(AgentState)

    # Nodes
    workflow.add_node("analyze_query", analyze_query_node)
    workflow.add_node("hybrid_retrieve", hybrid_retrieve_node)
    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("check_groundedness", check_groundedness_node)
    workflow.add_node("increment_retry", increment_retry)
    workflow.add_node("format_citations", format_citations_node)

    # Entry
    workflow.set_entry_point("analyze_query")

    # Linear flow
    workflow.add_edge("analyze_query", "hybrid_retrieve")
    workflow.add_edge("hybrid_retrieve", "generate_answer")
    workflow.add_edge("generate_answer", "check_groundedness")

    # Conditional routing after groundedness
    workflow.add_conditional_edges(
        "check_groundedness",
        route_after_groundedness,
        {
            "format_citations": "format_citations",
            "retry_generate": "increment_retry",
        },
    )

    # Retry loop: increment → re-generate → re-check
    workflow.add_edge("increment_retry", "generate_answer")

    # Exit
    workflow.add_edge("format_citations", END)

    return workflow.compile()


rag_agent = build_rag_graph()


def run_agent(
    query: str,
    history: list[dict[str, str]] | None = None,
    search_mode: str = "hybrid",
) -> dict:
    """
    Convenience wrapper — returns full final state as a plain dict.
    Ensures all required state keys are pre-filled.
    """
    initial_state: AgentState = {
        "original_query": query,
        "rewritten_query": "",
        "intent": "",
        "entities": [],
        "keywords": [],
        "dense_results": [],
        "sparse_results": [],
        "fused_results": [],
        "selected_context": [],
        "draft_answer": "",
        "final_answer": "",
        "groundedness": {},
        "citations": [],
        "retry_count": 0,
        "timings": {},
        "errors": [],
        "provider_meta": {},
        "chat_history": history or [],
        "search_mode": search_mode or "hybrid",
        "pipeline_trace": {},
    }
    return dict(rag_agent.invoke(initial_state))

