"""POST /api/chat — main chat endpoint with optional SSE streaming."""
from __future__ import annotations

import json
import logging
import uuid
from typing import AsyncIterator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from src.agent.graph import run_agent
from src.agent.nodes import NO_EVIDENCE_REPLY
from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    CitationSchema,
    GroundednessSchema,
    RetrievalBreakdown,
)
from src.config import settings
from src.managers import registry

logger = logging.getLogger(__name__)
router = APIRouter()


def _build_chat_response(
    query: str,
    state: dict,
    request_id: str,
    search_mode: str = "hybrid",
    cached: bool = False,
) -> ChatResponse:
    citations = [CitationSchema(**c) for c in state.get("citations", [])]
    groundedness = GroundednessSchema(**state.get("groundedness", {}))
    retrieval = RetrievalBreakdown(
        dense=state.get("dense_results", []),
        sparse=state.get("sparse_results", []),
        fused=state.get("fused_results", []),
        final=state.get("selected_context", []),
    )
    pipeline_trace = state.get("pipeline_trace", {})
    return ChatResponse(
        request_id=request_id,
        query=query,
        rewritten_query=state.get("rewritten_query", ""),
        intent=state.get("intent", ""),
        answer=state.get("final_answer") or state.get("draft_answer", ""),
        citations=citations,
        retrieval=retrieval,
        groundedness=groundedness,
        timings=state.get("timings", {}),
        provider_meta=state.get("provider_meta", {}),
        errors=state.get("errors", []),
        retry_count=state.get("retry_count", 0),
        search_mode=search_mode,
        cached=cached,
        pipeline_trace=pipeline_trace,
    )


@router.post("/api/chat", response_model=ChatResponse, tags=["chat"])
async def chat(req: ChatRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    request_id = str(uuid.uuid4())
    search_mode = (req.search_mode or "hybrid").lower().strip()
    logger.info("chat request_id=%s query='%s' mode=%s", request_id, req.query[:80], search_mode)

    if req.stream:
        return await _stream_chat(req, request_id)

    # Check Semantic Cache (only in default hybrid mode)
    q_vec = None
    if search_mode == "hybrid" and not req.history:
        try:
            from src.cache.semantic_cache import get_semantic_cache
            embedder = registry.get_embedder()
            q_vec = embedder.embed_query(req.query)
            cache = get_semantic_cache()
            cached_res = cache.get(req.query, q_vec)
            if cached_res:
                cached_res["request_id"] = request_id
                cached_res["cached"] = True
                cached_res["search_mode"] = search_mode
                return ChatResponse(**cached_res)
        except Exception as cache_exc:
            logger.warning("Semantic cache lookup skipped: %s", cache_exc)
            q_vec = None

    try:
        state = run_agent(req.query, history=req.history, search_mode=search_mode)
        res = _build_chat_response(req.query, state, request_id, search_mode=search_mode, cached=False)
        if q_vec and res.answer and not res.errors and search_mode == "hybrid":
            try:
                get_semantic_cache().put(req.query, q_vec, res.model_dump())
            except Exception as exc:
                logger.warning("Failed to store response in semantic cache: %s", exc)
        return res
    except Exception as exc:
        logger.error("Agent execution failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}")


async def _stream_chat(req: ChatRequest, request_id: str) -> StreamingResponse:
    """Stream response as SSE events."""

    async def event_generator() -> AsyncIterator[str]:
        try:
            from src.ingestion.chunkers import Chunk
            from src.agent.nodes import (
                analyze_query_node, hybrid_retrieve_node,
                check_groundedness_node, format_citations_node
            )
            from src.agent.prompts import SYSTEM_CITATION_PROMPT
            from src.agent.state import AgentState

            search_mode = (req.search_mode or "hybrid").lower().strip()
            initial: AgentState = {
                "original_query": req.query,
                "rewritten_query": "", "intent": "", "entities": [], "keywords": [],
                "dense_results": [], "sparse_results": [], "fused_results": [],
                "selected_context": [], "draft_answer": "", "final_answer": "",
                "groundedness": {}, "citations": [], "retry_count": 0,
                "timings": {}, "errors": [], "provider_meta": {},
                "chat_history": req.history or [],
                "search_mode": search_mode,
                "pipeline_trace": {},
            }

            s = dict(initial)
            s.update(analyze_query_node(s))  # type: ignore[arg-type]
            s.update(hybrid_retrieve_node(s))  # type: ignore[arg-type]

            chunks = [Chunk(**e["chunk"]) for e in s.get("selected_context", [])]

            if not chunks:
                answer = NO_EVIDENCE_REPLY
                full_text = answer
                yield f"data: {json.dumps({'token': answer})}\n\n"
            else:
                gen = registry.get_generator()
                prompt = gen.build_prompt(req.query, chunks)
                tokens = []
                async for token in gen.astream(prompt, system=SYSTEM_CITATION_PROMPT):
                    tokens.append(token)
                    yield f"data: {json.dumps({'token': token})}\n\n"
                full_text = "".join(tokens)

            s["draft_answer"] = full_text
            s.update(check_groundedness_node(s))  # type: ignore[arg-type]
            s.update(format_citations_node(s))   # type: ignore[arg-type]
            s["final_answer"] = full_text

            response = _build_chat_response(req.query, s, request_id, search_mode=search_mode, cached=False)
            yield f"data: {json.dumps({'done': True, 'response': response.model_dump()})}\n\n"

        except Exception as exc:
            logger.error("Stream error: %s", exc)
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"


    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"X-Request-ID": request_id},
    )
