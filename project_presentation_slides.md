# 📊 First Review Presentation: Modular RAG Customer Support Agent

---

## 🖥️ Slide 1: Project Overview & Title

### **Modular RAG Customer Support Agent**
> **A Production-Grade, Multi-Provider Retrieval-Augmented Generation System**

- **Domain**: Customer Support Automation & Enterprise AI Search
- **Primary Goal**: Deliver zero-hallucination, factually grounded, and cited support answers based on official documentation.
- **Key Differentiators**:
  - 🔄 **Pluggable Architecture**: Zero-code-change switching between Ollama, Gemini, and OpenAI.
  - 🔍 **Hybrid Retrieval**: Qdrant Dense Vector Search + BM25 Sparse Keyword Search fused via Reciprocal Rank Fusion (RRF).
  - 🤖 **LangGraph Workflow**: Multi-node agent state machine with intent classification, query rewriting, and bounded retry loops.
  - 🎯 **Verifiable Citations**: Inline markers `[1]`, `[2]` bound directly to source document excerpts and metadata.

---

## ❓ Slide 2: Problem Statement & Objectives

### **Customer Support Challenges in SaaS**
1. **Hallucinations & Inaccuracy**: Standard LLMs fabricate policies, pricing, or steps when answering customer queries.
2. **Lack of Verifiability**: Support agents and customers cannot verify the source documentation behind AI responses.
3. **Keyword vs. Semantic Mismatch**: Pure vector search misses exact technical error codes; pure keyword search misses conceptual context.
4. **Vendor Lock-In**: High dependency on proprietary LLM APIs without local or open-source fallbacks.

### **Project Objectives**
- **Strict Groundedness**: Ensure 100% of factual statements are backed by retrieved document chunks.
- **Hybrid Search Precision**: Combine vector semantic search with BM25 keyword matching for maximum recall and accuracy.
- **Pluggable Design**: Support on-premise/local LLMs (Ollama) and cloud APIs (Google Gemini, OpenAI) via environment flags.
- **Interactive UI**: Provide a premium React application with source drawers, inspection tools, and live system health monitoring.

---

## 🏗️ Slide 3: System Architecture & Technology Stack

```
               ┌────────────────────────────────────────────────────────┐
               │              React 18 + Vite Frontend                  │
               │   (Chat, Docs, Inspector, System Health, Settings)     │
               └───────────────────────────┬────────────────────────────┘
                                           │ REST / SSE
                                           ▼
               ┌────────────────────────────────────────────────────────┐
               │                  FastAPI Backend Server                │
               └───────────────────────────┬────────────────────────────┘
                                           │
                                           ▼
               ┌────────────────────────────────────────────────────────┐
               │               LangGraph Agent Workflow                 │
               │   (analyze → hybrid_retrieve → generate → check)       │
               └──────────────┬──────────────────────────┬──────────────┘
                              │                          │
                              ▼                          ▼
               ┌─────────────────────────────┐ ┌─────────────────────────┐
               │    Qdrant Dense Vector Store │ │    BM25 Sparse Index    │
               │    (all-MiniLM-L6-v2 384d)   │ │  (Exact Keyword Match)  │
               └─────────────────────────────┘ └─────────────────────────┘
```

### **Tech Stack**
- **Backend**: Python 3.11+, FastAPI, Structlog, Pytest, LangGraph
- **LLM Generators**: Google Gemini 2.5 Flash, Ollama (`llama3.2`), OpenAI (`gpt-4o-mini`)
- **Embedder**: HuggingFace SentenceTransformers (`all-MiniLM-L6-v2`), Gemini `text-embedding-004`
- **Vector Database**: Qdrant (Docker / In-Memory Fallback)
- **Frontend**: React 18, Vite, TypeScript, TailwindCSS, Lucide Icons, Glassmorphism UI

---

## 📥 Slide 4: Data Ingestion & Indexing Pipeline

```
  Raw Docs (.md, .pdf, .txt)
           │
           ▼
    Reader Manager (LlamaIndex / Custom Loader)
           │
           ▼
   Chunker Manager (Sentence / Markdown Splitter)
           │
     ┌─────┴────────────────────────┐
     ▼                              ▼
Dense Embedder (HuggingFace)   Sparse Tokenizer (Rank-BM25)
     │                              │
     ▼                              ▼
Qdrant Collection             BM25 Pickle Index
("support_docs", 384d)        (data/bm25.pkl)
```

1. **Document Loading**: Recursively reads files from `data/raw_docs/` with metadata (title, section, file path).
2. **Smart Chunking**: Splits text using configurable chunk sizes (Sentence Chunking / Markdown Section Chunking).
3. **Dual Indexing**:
   - Generates 384-dimensional dense embeddings and indexes into Qdrant.
   - Tokenizes text and builds an inverted BM25 keyword index saved to `data/bm25.pkl`.

---

## 🔎 Slide 5: Hybrid Retrieval & Reciprocal Rank Fusion (RRF)

### **Why Hybrid Search?**
- **Dense Vector Search**: Excels at semantic meaning (e.g., *"How do I change my billing info?"* matches *"updating payment methods"*).
- **Sparse BM25 Search**: Excels at exact tokens (e.g., *"error_code_401"*, *"billing@cloudscale.io"*).

### **Reciprocal Rank Fusion (RRF) Formula**
For each candidate chunk $d$:
$$RRF\_Score(d) = \sum_{m \in \{dense, sparse\}} \frac{1}{k + r_m(d)}$$
- $k = 60$ (smoothing constant)
- $r_m(d)$ = rank of chunk $d$ in retriever $m$

**Result**: Merges top dense and sparse results to produce optimal relevance rankings before sending to the LLM.

---

## 🔄 Slide 6: LangGraph Agent Workflow

```
               ┌─────────────────────────┐
               │    POST /api/chat       │
               └────────────┬────────────┘
                            │
                            ▼
                  analyze_query_node
         (Classify intent & rewrite query)
                            │
                            ▼
                 hybrid_retrieve_node
         (Dense + Sparse RRF retrieval)
                            │
                            ▼
                  generate_answer_node
       (LLM generation with inline [1], [2])
                            │
                            ▼
               check_groundedness_node
          (Verify factual support in context)
                   ├── Pass (>= 75%) ──► format_citations_node ──► Response
                   └── Fail (< 75%)  ──► Retry Loop (Max 2 Retries)
```

1. **Query Analysis**: Detects user intent (*Billing, Security, API, etc.*) and optimizes the query.
2. **Hybrid Retrieval**: Extracts top $K$ relevant chunks using RRF.
3. **Answer Generation**: Generates structured answers with enforced inline citation tags.
4. **Factual Verification**: Evaluates groundedness score ($0.0 - 1.0$). Retries with stricter prompts if ungrounded claims exist.

---

## 🔌 Slide 7: Pluggable Manager Architecture

### **Design Pattern: Registry & Pluggable Managers**
The codebase isolates pipeline components into swappable managers (`src/managers/registry.py`). Switching providers requires **zero code changes**—only updating `.env` or changing settings in the UI:

| Manager Component | Configurable Providers | Default Selection |
| :--- | :--- | :--- |
| **Reader Manager** | `llamaindex`, `markdown`, `custom` | `llamaindex` |
| **Chunker Manager** | `sentence`, `markdown`, `token` | `sentence` |
| **Embedder Manager** | `huggingface`, `gemini`, `ollama` | `huggingface` (`all-MiniLM-L6-v2`) |
| **Retriever Manager** | `hybrid`, `dense`, `sparse` | `hybrid` |
| **Generator Manager** | `gemini`, `ollama`, `openai` | `gemini` (`gemini-2.5-flash`) |
| **Evaluation Manager**| `heuristic`, `llm_judge` | `heuristic` |

---

## 🎨 Slide 8: Frontend UI & Interactive Experience

### **7 Built-in Application Views**
1. **💬 Chat Console**: Main conversational interface with structured markdown rendering, bold highlights, and interactive citation chips `[1]`, `[2]`.
2. **📄 Document Management**: Ingest, preview, and rebuild documentation indices live.
3. **🔍 Retrieval Inspector**: Inspect raw dense, sparse, and fused search scores side-by-side.
4. **⚡ Provider Configuration**: Real-time manager status and active LLM models.
5. **📊 Evaluation Center**: Run automated test suites to calculate accuracy scores.
6. **🩺 System Health**: Real-time dependency status (FastAPI, Qdrant, Ollama, Gemini).
7. **⚙️ Pipeline Settings**: Dynamic threshold tuning for RRF $K$, top $K$, and groundedness bounds.

---

## 🧪 Slide 9: Automated Evaluation & Verification Metrics

### **Evaluation Framework (`src/evaluation/`)**
Automated evaluation dataset (`data/eval_set/qa_pairs.jsonl`) runs against 4 core metrics:

1. **Faithfulness**: Measures if the answer is strictly derived from retrieved context.
2. **Answer Relevancy**: Evaluates how directly the answer addresses the user query.
3. **Citation Accuracy**: Validates that inline markers `[1]` correspond to true source excerpts.
4. **Citation Presence**: Verifies that every factual claim contains at least one citation.

> **Report Generation**: Evaluation outputs formatted Markdown reports directly to `data/reports/eval_report.md`.

---

## 🎯 Slide 10: Current Status & Future Roadmap

### **Current Achievements (Review 1 Milestone)**
- ✅ **Fully Functional FastAPI Backend & React Frontend**
- ✅ **Google Gemini 2.5 Flash & Local Ollama Integration**
- ✅ **Hybrid Qdrant + BM25 Retrieval Engine with RRF**
- ✅ **Structured Markdown Renderer with Interactive Citation Drawers**
- ✅ **Resilient In-Memory Vector Store Fallback**

### **Future Roadmap (Review 2 & Final Review)**
- 🔒 **Multi-Tenant User Authentication & Role-Based Access Control (RBAC)**
- 🗣️ **Voice Input & Speech-to-Text Support**
- 📈 **Real-Time Analytics Dashboard for Unanswered Queries**
- 🔄 **Automated Webhook Document Synchronization**
