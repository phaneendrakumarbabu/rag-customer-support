"""
AgentState — full TypedDict with all spec fields.
Uses Annotated reducers for list fields so LangGraph merges them correctly.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict

from pydantic import BaseModel


class GroundednessResult(BaseModel):
    passed: bool = False
    score: float = 0.0
    unsupported_claims: List[str] = []
    reason: str = ""


class Citation(BaseModel):
    citation_number: int
    doc_title: str
    source_file: str
    file_name: str = ""
    section_heading: str = "General"
    excerpt: str = ""
    url: Optional[str] = None
    chunk_id: str = ""
    page: int = 0
    retrieval_score: float = 0.0


class AgentState(TypedDict):
    # Query
    original_query: str
    rewritten_query: str
    intent: str
    entities: List[str]
    keywords: List[str]

    # Retrieval
    dense_results: List[Dict[str, Any]]    # (chunk_dict, score)
    sparse_results: List[Dict[str, Any]]
    fused_results: List[Dict[str, Any]]
    selected_context: List[Dict[str, Any]]  # final chunks with scores

    # Generation
    draft_answer: str
    final_answer: str

    # Quality
    groundedness: Dict[str, Any]           # GroundednessResult.model_dump()
    citations: List[Dict[str, Any]]        # Citation.model_dump()

    # Control
    retry_count: int
    timings: Dict[str, float]
    errors: List[str]

    # Meta
    provider_meta: Dict[str, Any]

    # Academic & Observability extensions
    chat_history: List[Dict[str, str]]     # [{"role": "user"|"assistant", "content": "..."}]
    search_mode: str                       # "hybrid" | "dense" | "sparse"
    pipeline_trace: Dict[str, Any]         # structured step-by-step trace
