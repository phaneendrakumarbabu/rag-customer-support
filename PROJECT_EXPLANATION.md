# 📘 Modular RAG Customer Support Agent — Simple Project Explanation

Welcome to the comprehensive, easy-to-understand guide for the **Modular RAG Customer Support Agent**. 

This document explains what this project does, how it works under the hood, and why its architecture is built to enterprise standards—explained in plain, simple language.

---

## 🎯 1-Minute Executive Summary

### The Problem
Traditional AI chatbots (like standard ChatGPT) often **hallucinate**—meaning they confidently make up fake policies, wrong prices, or incorrect troubleshooting steps when answering customer support questions.

### The Solution: Retrieval-Augmented Generation (RAG)
This project builds an **AI Customer Support Assistant** that:
1. **Reads** your actual company help documentation.
2. **Searches** for the exact relevant paragraphs before answering.
3. **Generates** answers using *only* facts found in your documentation.
4. **Attaches clickable citations** (`[1]`, `[2]`) so customers can verify every claim.
5. **Self-checks for accuracy** before sending the answer to prevent hallucinations.

---

## 💡 How It Works: The 5-Step "Digital Librarian" Analogy

Think of this system as a **super-fast digital librarian** working at a customer service desk:

```text
  [Customer Asks a Question]
              │
              ▼
  ┌────────────────────────┐
  │ 1. Read & Chunk        │ Slice long manuals into small index cards
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │ 2. Dual Indexing       │ Store cards in Vector DB (Meaning) + BM25 (Keywords)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │ 3. Hybrid Search       │ Search both catalogs & combine top hits (RRF)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │ 4. Answer Generation   │ Write answer strictly using retrieved cards with [1], [2]
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │ 5. Quality Check       │ Fact-check answer & format clickable citation links
  └───────────┬────────────┘
              │
              ▼
  [Accurate Answer Delivered to Customer]
```

---

### 📖 Step 1: Read & Chunk Documentation
- **What happens**: You put company support markdowns into `data/raw_docs/` (e.g., refund policies, GDPR retention guides, error codes).
- **The Process**: The system reads these files and slices long text into small, 2-paragraph index cards called **chunks**.
- **Why?**: Long documents are too large and slow for AI to search. Small chunks make search fast and precise.

---

### 🗂️ Step 2: Dual Indexing (Building Two Catalogs)
The system stores the index cards in **two complementary search systems**:

1. **Concept Catalog (Qdrant Vector Database)**:
   - Converts text into 384-dimensional mathematical numbers called **embeddings** (`all-MiniLM-L6-v2`).
   - Understands *meanings* (e.g., it knows that "pricing", "cost", and "billing" are related concepts).
2. **Keyword Catalog (BM25 Index)**:
   - Acts like a traditional index in the back of a textbook.
   - Searches for *exact terms* (e.g., product error codes like `ERR-404` or exact serial numbers).

---

### 🔍 Step 3: Smart Hybrid Retrieval & Fusion
When a customer asks: *"How long do you keep my account data after deletion?"*

1. **Query Analysis**: The AI analyzes the intent and rewrites the query for optimal search.
2. **Dual Search**: It runs a vector search in Qdrant AND a keyword search in BM25 simultaneously.
3. **Reciprocal Rank Fusion (RRF)**: It merges the results using a mathematical ranking formula to select the **top 6 most relevant document cards**.

---

### ✍️ Step 4: Answer Generation with Source Tags
The selected document cards are sent to the LLM (Google Gemini 2.5 Flash or Ollama `llama3.2`).

- **Strict Prompt**: The AI is instructed: *"Answer the user's question using ONLY the provided document cards. Tag every claim with [1], [2], etc."*
- **No Evidence Refusal**: If no relevant documents are found, the AI refuses to guess and replies:
  > *"I couldn't find enough information in the available documentation to answer that confidently."*

---

### 🛡️ Step 5: Anti-Hallucination Check & Citation Links
Before sending the response to the customer:

1. **Groundedness Evaluation**: A Quality Inspector node checks if the draft answer is 100% supported by the document cards.
2. **Bounded Retry Loop**: If unsupported claims are found, the agent automatically loops back and rewrites the answer with a stricter prompt.
3. **Citation Formatting**: Validated tags like `[1]` are converted into **interactive UI citation cards** displaying the source file name, section heading, line excerpt, and relevance score.

---

## 🏗️ Technical Component Architecture

```
                    ┌─────────────────────────┐
                    │  React 18 Dashboard UI  │
                    │  (Port 5173 / HTTP SSE) │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │   FastAPI REST Backend  │
                    │      (Port 8000)        │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │ LangGraph Agent Graph   │
                    └────────────┬────────────┘
          ┌──────────────────────┼──────────────────────┐
          │                      │                      │
          ▼                      ▼                      ▼
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│ Qdrant Vector DB │   │  BM25 Keyword    │   │ LLM Generator    │
│ (Dense Search)   │   │  (Sparse Search) │   │ (Gemini/Ollama)  │
└──────────────────┘   └──────────────────┘   └──────────────────┘
```

---

## 🌟 Top 5 Standout Features

| Feature | Description | Business/Technical Benefit |
| :--- | :--- | :--- |
| **Hybrid Search (Qdrant + BM25)** | Combines vector semantic search with exact keyword matching via RRF. | Achieves higher search precision than vector-only or keyword-only systems. |
| **Zero Hallucination Guardrails** | LangGraph bounded retry loop checks groundedness before answering. | Protects brand reputation by preventing made-up policies. |
| **Clickable Source Citations** | Every sentence is linked to verified source excerpts. | Builds customer trust and compliance transparency. |
| **Multi-Provider Flexibility** | Switch between local free AI (Ollama) and cloud AI (Gemini) via `.env`. | Eliminates vendor lock-in and reduces API costs. |
| **Automated Evaluation Engine** | Runs heuristic benchmarks for Faithfulness, Relevancy & Citation Accuracy. | Enables continuous monitoring and quantitative optimization. |

---

## 📁 Key File Map

- ⚙️ **[`src/config.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/config.py)**: Central configuration & environment variables.
- 🔁 **[`src/agent/graph.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/agent/graph.py)**: LangGraph state machine assembly & conditional retry logic.
- 🧩 **[`src/agent/nodes.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/agent/nodes.py)**: Step-by-step agent functions (Query analysis, retrieval, generation, groundedness check, citations).
- 📦 **[`src/ingestion/index_builder.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/ingestion/index_builder.py)**: Reads raw docs, builds Qdrant collection & BM25 pickle index.
- 🔎 **[`src/retrieval/retriever_manager.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/retrieval/retriever_manager.py)**: Dense + Sparse + Reciprocal Rank Fusion implementation.
- 🌐 **[`src/api/main.py`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/src/api/main.py)**: FastAPI backend routes (`/api/chat`, `/api/documents`, `/api/settings`, `/health`).
- 💻 **[`frontend/src/App.tsx`](file:///c:/Users/gorup/Downloads/Rag%20customer%20support/frontend/src/App.tsx)**: React frontend dashboard with 7 views.

---

## 🎓 Summary for Presentations & Course Defense

If presenting this project to evaluators or interviewers, highlight these three takeaways:

1. **Enterprise Relevance**: It solves the biggest bottleneck in production LLM deployment—**hallucinations and lack of trust**.
2. **Modern AI Stack**: Uses **LangGraph**, **Qdrant**, **FastAPI**, **React 18**, **BM25**, and **Pydantic v2**.
3. **Scientifically Measurable**: Includes an automated evaluation harness that generates markdown/JSON reports on accuracy and faithfulness metrics.
