# How to Start the Modular RAG Customer Support Agent

This guide provides step-by-step instructions and complete command lines to start both the backend API and frontend dashboard for the Modular RAG Customer Support Agent.

---

## 📋 Prerequisites

- **Python**: 3.11 or higher
- **Node.js**: v18 or higher (with `npm`)
- **Docker** *(Optional)*: Docker Desktop for running Qdrant in a container. If Docker is not running, the application automatically uses persistent local disk storage.
- **Ollama / Gemini** *(Optional)*: 
  - For local free generation: Install [Ollama](https://ollama.com/) and run `ollama pull llama3.2`.
  - For cloud generation: Provide your `GEMINI_API_KEY` in `.env`.

---

## 🛠️ Step-by-Step Quickstart Guide

### 1. Environment Setup

Copy `.env.example` to `.env` if you haven't already:

```bash
# Windows PowerShell / CMD
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Ensure `.env` contains your preferred configuration (defaults work out-of-the-box):

```env
READER_PROVIDER=llamaindex
CHUNKER_PROVIDER=sentence
EMBEDDER_PROVIDER=huggingface
RETRIEVER_PROVIDER=hybrid
GENERATOR_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
```

---

### 2. Ingest Seed Documents & Build Hybrid Vector Store

Run the ingestion script to process raw documentation markdowns (`data/raw_docs/`), generate 384-dimensional dense vector embeddings (`all-MiniLM-L6-v2`), and construct the Qdrant + BM25 search indices:

```bash
python -m src.ingestion.index_builder
```

*Expected output:*
```text
[OK] Ingestion complete: 8 documents -> 8 chunks indexed.
```

---

### 3. Start the Backend Server (FastAPI)

Launch the FastAPI backend server on port `8000`:

```bash
python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --reload
```

- **API Base URL**: `http://127.0.0.1:8000`
- **Interactive Swagger Docs**: `http://127.0.0.1:8000/docs`
- **Health Check Endpoint**: `http://127.0.0.1:8000/health`

---

### 4. Start the Frontend Server (React + Vite)

Open a **new terminal tab/window**, navigate to the `frontend` folder, and start the Vite dev server:

#### On Windows (PowerShell / CMD):
```cmd
cd frontend
cmd /c "npm run dev -- --host 127.0.0.1 --port 5173"
```

#### On macOS / Linux:
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

- **Frontend Dashboard URL**: `http://127.0.0.1:5173/`

---

## 🐳 Alternative: Running with Docker Compose

If you have Docker Desktop installed and prefer containerized execution:

```bash
# Start Qdrant vector database container
docker-compose up -d qdrant

# Build and start the full application (Backend + Frontend)
docker-compose up -d --build
```

---

## 🧪 Verification & Testing Commands

### Verify System Health
```bash
python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/api/health').read().decode())"
```

### Test RAG Agent Query via API
```bash
python -c "import urllib.request, json; req = urllib.request.Request('http://127.0.0.1:8000/api/chat', data=json.dumps({'query': 'What is the data retention policy?'}).encode('utf-8'), headers={'Content-Type': 'application/json'}); print(urllib.request.urlopen(req).read().decode())"
```

### Run Test Suite
```bash
pytest -q
```

### Run Evaluation Harness
```bash
python -m src.evaluation.run_eval
```

---

## 🌐 Application URL Summary

| Component | URL | Description |
| :--- | :--- | :--- |
| **Frontend Web App** | [http://127.0.0.1:5173/](http://127.0.0.1:5173/) | Interactive React 18 RAG Dashboard |
| **Backend REST API** | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) | FastAPI application base |
| **Swagger API Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Interactive API documentation |
| **System Health API** | [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) | Dependency & component health metrics |
