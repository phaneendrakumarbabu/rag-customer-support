"""
LangGraph agent nodes — each node is a pure function (state in → dict out).
All nodes have bounded retry, logging, and timing instrumentation.
"""
from __future__ import annotations

import json
import logging
import re
import time
from typing import Any, Dict, List

from src.agent.prompts import (
    CONTEXTUAL_INTENT_ANALYSIS_PROMPT,
    GROUNDEDNESS_CHECK_PROMPT,
    INTENT_ANALYSIS_PROMPT,
    SYSTEM_CITATION_PROMPT,
    SYSTEM_CITATION_STRICT_PROMPT,
)
from src.agent.state import AgentState, Citation, GroundednessResult
from src.config import settings
from src.ingestion.chunkers import Chunk

# Ensure all implementations are registered
import src.ingestion.loaders           # noqa: F401
import src.ingestion.chunkers          # noqa: F401
import src.ingestion.embedder          # noqa: F401
import src.retrieval.retriever_manager  # noqa: F401
import src.generators.generator_manager  # noqa: F401

from src.managers import registry

logger = logging.getLogger(__name__)

NO_EVIDENCE_REPLY = (
    "I couldn't find enough information in the available documentation "
    "to answer that confidently."
)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _chunks_from_state(state: AgentState) -> List[Chunk]:
    return [Chunk(**entry["chunk"]) for entry in state.get("selected_context", [])]


def _scored_chunks_from_state(state: AgentState) -> List[tuple]:
    return [(Chunk(**e["chunk"]), e["score"]) for e in state.get("selected_context", [])]


def _parse_json_safe(text: str, default: dict) -> dict:
    """Extract first JSON object from LLM text; return default on failure."""
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return default


# ─── Node: analyze_query ──────────────────────────────────────────────────────

def analyze_query_node(state: AgentState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    question = state["original_query"].strip()
    chat_history = state.get("chat_history", [])
    timings = dict(state.get("timings", {}))

    # Try LLM intent analysis; fall back to simple heuristic
    try:
        gen = registry.get_generator()
        if chat_history and len(chat_history) > 0:
            formatted_history = "\n".join([
                f"{turn.get('role', 'User').capitalize()}: {turn.get('content', '')}"
                for turn in chat_history[-6:]  # Up to last 3 conversational turns
                if turn.get("content")
            ])
            prompt = CONTEXTUAL_INTENT_ANALYSIS_PROMPT.format(
                history=formatted_history,
                question=question,
            )
        else:
            prompt = INTENT_ANALYSIS_PROMPT.format(question=question)

        raw = gen.generate(prompt)
        parsed = _parse_json_safe(raw, {})
        intent = parsed.get("intent", "general")
        entities = parsed.get("entities", [])
        keywords = parsed.get("keywords", question.split()[:5])
        rewritten = parsed.get("rewritten", question)
    except Exception as exc:
        logger.warning("Intent analysis LLM call failed (%s) — using heuristic.", exc)
        intent = "general"
        entities = []
        keywords = question.lower().split()[:8]
        words = question.split()
        rewritten = question if len(words) >= 3 else f"{question} guide how to support"

    timings["analyze_query_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "rewritten_query": rewritten,
        "intent": intent,
        "entities": entities,
        "keywords": keywords,
        "timings": timings,
    }


# ─── Node: hybrid_retrieve ───────────────────────────────────────────────────

def hybrid_retrieve_node(state: AgentState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    query = state.get("rewritten_query") or state["original_query"]
    search_mode = (state.get("search_mode") or "hybrid").lower().strip()
    timings = dict(state.get("timings", {}))
    errors = list(state.get("errors", []))

    from src.retrieval.dense import dense_search
    from src.retrieval.sparse import sparse_search
    from src.retrieval.fusion import reciprocal_rank_fusion
    from src.retrieval.reranker import Reranker

    dense, sparse, fused, final = [], [], [], []

    try:
        if search_mode == "dense":
            dense = dense_search(query, settings.FINAL_TOP_K)
            final = dense[:settings.FINAL_TOP_K]
        elif search_mode == "sparse":
            sparse = sparse_search(query, settings.FINAL_TOP_K)
            final = sparse[:settings.FINAL_TOP_K]
        else:
            # Hybrid search with concurrent execution
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=2) as executor:
                f_dense = executor.submit(dense_search, query, settings.DENSE_TOP_K)
                f_sparse = executor.submit(sparse_search, query, settings.SPARSE_TOP_K)
                dense = f_dense.result()
                sparse = f_sparse.result()

            fused = reciprocal_rank_fusion(
                [dense, sparse], k=settings.RRF_K, top_k=settings.FINAL_TOP_K * 3
            )
            filtered = Reranker().filter_and_rerank(query, fused)
            final = filtered[:settings.FINAL_TOP_K]
    except Exception as exc:
        logger.error("Retrieval failed: %s", exc)
        errors.append(f"retrieval_error: {exc}")
        dense, sparse, fused, final = [], [], [], []

    def _ser(lst):
        return [{"chunk": c.model_dump(), "score": s} for c, s in lst]

    timings["retrieval_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "dense_results": _ser(dense),
        "sparse_results": _ser(sparse),
        "fused_results": _ser(fused),
        "selected_context": _ser(final),
        "timings": timings,
        "errors": errors,
    }


# ─── Node: generate_answer ────────────────────────────────────────────────────

def generate_answer_node(state: AgentState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    question = state["original_query"]
    chunks = _chunks_from_state(state)
    retry_count = state.get("retry_count", 0)
    timings = dict(state.get("timings", {}))
    errors = list(state.get("errors", []))

    if not chunks:
        timings["generate_ms"] = 0.0
        return {
            "draft_answer": NO_EVIDENCE_REPLY,
            "timings": timings,
            "errors": errors,
        }

    system = SYSTEM_CITATION_STRICT_PROMPT if retry_count > 0 else SYSTEM_CITATION_PROMPT

    try:
        gen = registry.get_generator()
        prompt = gen.build_prompt(question, chunks)
        answer = gen.generate(prompt, system=system)
    except Exception as exc:
        logger.error("Generation failed: %s", exc)
        errors.append(f"generation_error: {exc}")
        answer = str(exc)

    try:
        gen_inst = registry.get_generator()
        model_name = getattr(gen_inst, "model_name", "unknown")
    except Exception:
        model_name = "unknown"

    timings["generate_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    provider_meta = {
        "provider": registry.active_generator,
        "model": model_name,
    }
    return {
        "draft_answer": answer,
        "timings": timings,
        "errors": errors,
        "provider_meta": provider_meta,
    }


# ─── Node: check_groundedness ─────────────────────────────────────────────────

def check_groundedness_node(state: AgentState) -> Dict[str, Any]:
    t0 = time.perf_counter()
    answer = state.get("draft_answer", "")
    chunks = _chunks_from_state(state)
    timings = dict(state.get("timings", {}))
    errors = list(state.get("errors", []))

    # Fast-path: no-evidence replies are always "grounded" (it's a refusal)
    if answer == NO_EVIDENCE_REPLY or not chunks:
        result = GroundednessResult(passed=True, score=1.0, reason="no-evidence refusal")
        timings["groundedness_ms"] = 0.0
        return {"groundedness": result.model_dump(), "timings": timings}

    context_str = "\n\n".join(
        f"[{i+1}] {c.content}" for i, c in enumerate(chunks)
    )
    prompt = GROUNDEDNESS_CHECK_PROMPT.format(context=context_str, answer=answer)

    try:
        gen = registry.get_generator()
        raw = gen.generate(prompt)
        parsed = _parse_json_safe(raw, {})
        result = GroundednessResult(
            passed=bool(parsed.get("passed", False)),
            score=float(parsed.get("score", 0.5)),
            unsupported_claims=parsed.get("unsupported_claims", []),
            reason=parsed.get("reason", ""),
        )
        # Heuristic fallback: if LLM gave unparseable response, check for citations
        if not parsed:
            has_citations = bool(re.search(r'\[\d+\]', answer))
            result = GroundednessResult(
                passed=has_citations,
                score=0.8 if has_citations else 0.3,
                reason="heuristic: citation presence check",
            )
    except Exception as exc:
        logger.warning("Groundedness check failed (%s) — using heuristic.", exc)
        errors.append(f"groundedness_error: {exc}")
        has_citations = bool(re.search(r'\[\d+\]', answer))
        result = GroundednessResult(
            passed=has_citations,
            score=0.8 if has_citations else 0.3,
            reason="heuristic fallback",
        )

    timings["groundedness_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return {"groundedness": result.model_dump(), "timings": timings, "errors": errors}


# ─── Node: format_citations ───────────────────────────────────────────────────

def format_citations_node(state: AgentState) -> Dict[str, Any]:
    answer = state.get("draft_answer", "")
    scored_chunks = _scored_chunks_from_state(state)
    chunks = [c for c, _ in scored_chunks]
    scores = [s for _, s in scored_chunks]

    citations: List[Dict[str, Any]] = []

    if chunks and answer != NO_EVIDENCE_REPLY:
        used_indices = set(int(m) for m in re.findall(r'\[(\d+)\]', answer))
        for idx in sorted(used_indices):
            if 1 <= idx <= len(chunks):
                chunk = chunks[idx - 1]
                score = scores[idx - 1] if idx - 1 < len(scores) else 0.0
                excerpt = chunk.content[:250].rstrip()
                if len(chunk.content) > 250:
                    excerpt += "…"
                citations.append(Citation(
                    citation_number=idx,
                    doc_title=chunk.doc_title,
                    source_file=chunk.source_file,
                    file_name=chunk.file_name or chunk.source_file,
                    section_heading=chunk.section_heading,
                    excerpt=excerpt,
                    url=chunk.url,
                    chunk_id=chunk.chunk_id,
                    page=chunk.page,
                    retrieval_score=round(score, 4),
                ).model_dump())

    # Build Structured Academic Pipeline Trace
    dense_results = state.get("dense_results", [])
    sparse_results = state.get("sparse_results", [])
    fused_results = state.get("fused_results", [])
    selected_context = state.get("selected_context", [])
    search_mode = state.get("search_mode", "hybrid")

    top_chunks_trace = []
    for sc in selected_context[:5]:
        c_dict = sc.get("chunk", {})
        sc_score = sc.get("score", 0.0)
        c_content = c_dict.get("content", "")
        preview = c_content[:180].rstrip() + ("…" if len(c_content) > 180 else "")
        top_chunks_trace.append({
            "doc_title": c_dict.get("doc_title", "Document"),
            "source_file": c_dict.get("source_file", ""),
            "section": c_dict.get("section_heading", "General"),
            "score": round(float(sc_score), 4),
            "preview": preview,
        })

    pipeline_trace = {
        "query_analysis": {
            "original_query": state.get("original_query", ""),
            "rewritten_query": state.get("rewritten_query", state.get("original_query", "")),
            "intent": state.get("intent", "general"),
            "entities": state.get("entities", []),
            "keywords": state.get("keywords", []),
        },
        "retrieval": {
            "mode": search_mode,
            "dense_count": len(dense_results),
            "dense_top_score": round(dense_results[0]["score"], 4) if dense_results else 0.0,
            "sparse_count": len(sparse_results),
            "sparse_top_score": round(sparse_results[0]["score"], 4) if sparse_results else 0.0,
            "fused_count": len(fused_results),
            "selected_count": len(selected_context),
            "top_chunks": top_chunks_trace,
        },
        "groundedness": state.get("groundedness", {"score": 0.0, "passed": False, "reason": ""}),
        "timings": state.get("timings", {}),
    }

    return {"final_answer": answer, "citations": citations, "pipeline_trace": pipeline_trace}
