# Modular RAG Customer Support Agent

A **production-grade Retrieval-Augmented Generation (RAG) Customer Support Agent** featuring:

- **Hybrid Retrieval**: Qdrant dense vector search + BM25 keyword search fused via Reciprocal Rank Fusion (RRF)
- **LangGraph Agent**: Multi-node workflow with query rewriting, groundedness checking, and bounded retry
- **Source Citations**: Inline `[1]`, `[2]` markers tied to actual retrieved chunks — never fabricated
- **Swappable Managers**: ReaderManager, ChunkerManager, EmbedderManager, RetrieverManager, GeneratorManager, EvaluationManager
- **Multi-provider**: Ollama (local, free), OpenAI, Google Gemini — switch via env var, no code changes
- **FastAPI backend**: `/api/chat` (JSON + SSE streaming), `/api/documents`, `/api/settings`, `/api/evaluation`
- **Premium React UI**: 7 views — Chat, Documents, Retrieval Inspector, Providers, Evaluation, System Health, Settings
- **Automated Evaluation**: Heuristic metrics (Faithfulness, Answer Relevancy, Citation Accuracy) written to `data/reports/`

---

## Quickstart (zero paid APIs)

### Prerequisites
- Python 3.11+
- Node.js 18+
- [Ollama](https://ollama.com/) with `llama3.2` pulled:
  ```bash
  ollama pull llama3.2
  ```

### 1. Install backend
```bash
pip install -e .
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env — defaults work with Ollama (no keys needed)
```

### 3. Start Qdrant (optional — falls back to in-memory if unavailable)
```bash
docker-compose up -d qdrant
```

### 4. Ingest seed documents
```bash
python -m src.ingestion.index_builder
```

### 5. Start backend
```bash
uvicorn src.api.main:app --reload
```
API docs: http://localhost:8000/docs

### 6. Start frontend
```bash
cd frontend && npm install && npm run dev
```
UI: http://localhost:5173

### 7. Run evaluation
```bash
python -m src.evaluation.run_eval
# Report written to data/reports/eval_report.md
```

### 8. Run tests
```bash
pytest -q
```

---

## Switching Providers

Change provider via `.env` — no code changes required:

```env
# Switch generator to OpenAI
GENERATOR_PROVIDER=openai
OPENAI_API_KEY=sk-...

# Switch generator to Gemini
GENERATOR_PROVIDER=gemini
GEMINI_API_KEY=...

# Use markdown chunker
CHUNKER_PROVIDER=markdown
```

---

## Architecture

```
POST /api/chat
    ↓
AgentGraph (LangGraph)
    ↓
analyze_query → hybrid_retrieve → generate_answer → check_groundedness
    ↑                                                      ↓ (fail + retry < MAX)
    └────────────────── increment_retry ───────────────────┘
                                          ↓ (pass)
                               format_citations → END
    ↓
ChatResponse { answer, citations, groundedness, timings, retrieval }
```

**Managers** (each is a swappable registry):

| Manager | Implementations |
|---------|----------------|
| ReaderManager | `llamaindex` |
| ChunkerManager | `sentence`, `markdown` |
| EmbedderManager | `huggingface` (default), `ollama`, `openai`, `gemini` |
| RetrieverManager | `hybrid` (default), `dense`, `sparse` |
| GeneratorManager | `ollama` (default), `openai`, `gemini` |
| EvaluationManager | heuristic (built-in), extendable |

---

## Directory Structure

```
data/
  raw_docs/          # 8 seed SaaS help-center markdowns
  eval_set/qa.json   # 22 Q/A pairs across 8 categories
  reports/           # generated eval reports (.md + .json)
  bm25.pkl           # BM25 index (auto-generated)
  embeddings_cache.db # SQLite embedding cache (auto-generated)
src/
  config.py          # All env vars (Pydantic Settings)
  managers.py        # Swappable manager registry
  ingestion/
    loaders.py       # Document readers (LlamaIndex)
    chunkers.py      # Sentence + markdown chunkers
    embedder.py      # Multi-provider embedders + SQLite cache
    index_builder.py # Orchestrate Read→Chunk→Embed→Index
  retrieval/
    dense.py         # Qdrant cosine search
    sparse.py        # BM25 keyword search
    fusion.py        # Reciprocal Rank Fusion (RRF)
    reranker.py      # Min-score threshold filter
    retriever_manager.py  # Hybrid retriever + breakdown
  generators/
    base.py          # Abstract BaseGenerator
    ollama_generator.py
    openai_generator.py
    gemini_generator.py
    generator_manager.py
  agent/
    state.py         # AgentState TypedDict + GroundednessResult + Citation
    prompts.py       # Citation, rewrite, groundedness, intent prompts
    nodes.py         # All LangGraph nodes
    graph.py         # Graph assembly + run_agent() helper
  evaluation/
    metrics.py       # Heuristic evaluation metrics
    run_eval.py      # Evaluation runner
    report.py        # MD + JSON report writer
  api/
    main.py          # FastAPI app + CORS + structlog
    schemas.py       # Pydantic v2 request/response models
    dependencies.py  # DI providers
    routes/
      health.py      # GET /health
      chat.py        # POST /api/chat (JSON + SSE)
      documents.py   # CRUD /api/documents
      settings.py    # GET/PATCH /api/settings
      evaluation.py  # POST/GET /api/evaluation
frontend/            # React 18 + Vite + Tailwind + Lucide
tests/
  unit/              # Config, chunkers, cache, RRF, citations, metrics
  integration/       # API endpoints with mocked services
  agent/             # Full agent flow tests
pyproject.toml
Dockerfile
docker-compose.yml
Makefile
.env.example
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | System health (Qdrant, Ollama, cache sizes) |
| GET | `/api/settings` | Pipeline config + provider status |
| PATCH | `/api/settings` | Update retrieval knobs + active providers |
| POST | `/api/chat` | Ask a question (`stream=true` for SSE) |
| GET | `/api/documents` | List indexed documents |
| POST | `/api/documents/ingest` | Upload + ingest files |
| DELETE | `/api/documents/{id}` | Remove document + rebuild index |
| POST | `/api/evaluation/run` | Run evaluation harness |
| GET | `/api/evaluation/latest` | Fetch latest evaluation results |

---

## Failure Modes

| Condition | Behavior |
|-----------|----------|
| Ollama down | Returns `"Local generation provider unavailable..."` with HTTP 200 |
| Qdrant unreachable | Auto-fallback to in-memory Qdrant + warning log |
| Missing cloud API key | Provider disabled, graceful error on init |
| Bad/corrupt document | Logged + skipped, ingestion continues |
| No retrieval hits | Returns `"I couldn't find enough information..."` |
| Ungrounded answer | Retries up to `MAX_AGENT_RETRIES` with stricter prompt |

---

## Evaluation

The evaluation harness runs against `data/eval_set/qa.json` (22 Q/A pairs across 8 categories):

```bash
python -m src.evaluation.run_eval
```

Metrics computed per case:
- **Faithfulness** — grounded in retrieved context
- **Answer Relevancy** — token overlap with ground truth
- **Citation Accuracy** — expected sources retrieved and cited
- **Citation Presence** — `[N]` markers present

Reports saved to:
- `data/reports/eval_report.md`
- `data/reports/eval_report.json`
