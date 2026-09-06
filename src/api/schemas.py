"""
Pydantic v2 schemas for all API request/response models.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid


# ─── Chat ─────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=4096)
    stream: bool = False
    filters: Optional[Dict[str, Any]] = None
    history: Optional[List[Dict[str, str]]] = None
    search_mode: str = "hybrid"


class CitationSchema(BaseModel):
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


class RetrievalBreakdown(BaseModel):
    dense: List[Dict[str, Any]] = []
    sparse: List[Dict[str, Any]] = []
    fused: List[Dict[str, Any]] = []
    final: List[Dict[str, Any]] = []


class GroundednessSchema(BaseModel):
    passed: bool = False
    score: float = 0.0
    unsupported_claims: List[str] = []
    reason: str = ""


class ChatResponse(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    rewritten_query: str = ""
    intent: str = ""
    answer: str
    citations: List[CitationSchema] = []
    retrieval: RetrievalBreakdown = Field(default_factory=RetrievalBreakdown)
    groundedness: GroundednessSchema = Field(default_factory=GroundednessSchema)
    timings: Dict[str, float] = {}
    provider_meta: Dict[str, Any] = {}
    errors: List[str] = []
    retry_count: int = 0
    search_mode: str = "hybrid"
    cached: bool = False
    pipeline_trace: Dict[str, Any] = Field(default_factory=dict)


# ─── Documents ────────────────────────────────────────────────────────────────

class DocumentInfo(BaseModel):
    doc_id: str
    file_name: str
    source_file: str
    document_type: str = "unknown"
    chunk_count: int = 0
    file_size_bytes: int = 0
    status: str = "indexed"


class IngestResponse(BaseModel):
    status: str
    message: str
    doc_count: int = 0
    chunk_count: int = 0


class DeleteResponse(BaseModel):
    status: str
    message: str


# ─── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    qdrant: str
    ollama: str
    gemini: str = "not_configured"
    embedding_cache_size: int = 0
    bm25_chunks: int = 0
    uptime_seconds: float = 0.0
    pipeline: Dict[str, Any] = {}
    active_generator: str = ""
    active_embedder: str = ""


# ─── Settings ─────────────────────────────────────────────────────────────────

class ProviderStatus(BaseModel):
    name: str
    status: str       # LOCAL | CLOUD | CONFIGURED | NOT_CONFIGURED | MISSING
    model: str = ""
    selected: bool = False


class SettingsResponse(BaseModel):
    generator_provider: str
    embedder_provider: str
    retriever_provider: str
    chunker_provider: str
    dense_top_k: int
    sparse_top_k: int
    final_top_k: int
    rrf_k: int
    min_relevance_score: float
    max_agent_retries: int
    groundedness_threshold: float
    providers: List[ProviderStatus] = []
    pipeline: Dict[str, Any] = {}


class SettingsPatch(BaseModel):
    generator_provider: Optional[str] = None
    embedder_provider: Optional[str] = None
    retriever_provider: Optional[str] = None
    chunker_provider: Optional[str] = None
    dense_top_k: Optional[int] = None
    sparse_top_k: Optional[int] = None
    final_top_k: Optional[int] = None
    rrf_k: Optional[int] = None
    min_relevance_score: Optional[float] = None


# ─── Evaluation ───────────────────────────────────────────────────────────────

class EvalSummaryResponse(BaseModel):
    status: str = "ok"
    total_cases: int = 0
    completed: int = 0
    avg_faithfulness: float = 0.0
    avg_answer_relevancy: float = 0.0
    avg_citation_accuracy: float = 0.0
    avg_citation_presence: float = 0.0
    avg_latency_seconds: float = 0.0
    pass_rate: float = 0.0
    overall_pass: bool = False
    report_path: Optional[str] = None
    cases: List[Dict[str, Any]] = []


class EvalRunRequest(BaseModel):
    dataset_path: str = "data/eval_set/qa.json"
