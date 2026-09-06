"""
FastAPI application entry point.
Mounts all routers, configures CORS, structlog, and startup ingestion.
"""
from __future__ import annotations

import logging
import os
import time

import structlog
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from src.config import settings

# ─── Logging ─────────────────────────────────────────────────────────────────
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.dev.ConsoleRenderer() if settings.APP_ENV == "development" else structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(
        getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    ),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
)
logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logger = structlog.get_logger()

# Ensure all implementations are registered before routing
import src.ingestion.loaders            # noqa: F401
import src.ingestion.chunkers           # noqa: F401
import src.ingestion.embedder           # noqa: F401
import src.retrieval.retriever_manager  # noqa: F401
import src.generators.generator_manager # noqa: F401

from src.api.routes import health, chat, documents, evaluation
from src.api.routes import settings as settings_route

from contextlib import asynccontextmanager

_startup_time = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    from src.managers import registry
    logger.info(
        "RAG agent started",
        generator=settings.GENERATOR_PROVIDER,
        embedder=settings.EMBEDDER_PROVIDER,
        retriever=settings.RETRIEVER_PROVIDER,
    )
    # Ensure data dirs exist
    os.makedirs(settings.RAW_DOCS_DIR, exist_ok=True)
    os.makedirs(settings.REPORTS_DIR, exist_ok=True)
    yield


# ─── App ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Modular RAG Customer Support Agent",
    version="1.0.0",
    description=(
        "Production-grade RAG pipeline with pluggable managers, LangGraph agent, "
        "hybrid Qdrant+BM25 search, source citations, and automated evaluation."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(settings_route.router)
app.include_router(evaluation.router)

# ─── Legacy compat endpoints ─────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root():
    # Serve frontend if built, otherwise redirect to docs
    frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist", "index.html"))
    if os.path.exists(frontend_dist):
        return FileResponse(frontend_dist)
    return RedirectResponse(url="/docs")


@app.get("/config", include_in_schema=False)
async def legacy_config():
    return RedirectResponse(url="/api/settings")


@app.post("/ask", include_in_schema=False)
async def legacy_ask(req: dict):
    from src.agent.graph import run_agent
    q = req.get("question", req.get("query", ""))
    state = run_agent(q)
    return JSONResponse({
        "question": q,
        "answer": state.get("final_answer") or state.get("draft_answer", ""),
        "citations": state.get("citations", []),
    })


@app.get("/assets/{filename}", include_in_schema=False)
async def serve_assets(filename: str):
    asset_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist", "assets", filename))
    if os.path.exists(asset_file):
        return FileResponse(asset_file)
    raise HTTPException(status_code=404, detail="Asset not found")


# ─── Static files (frontend build output) ────────────────────────────────────
frontend_dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
if os.path.isdir(frontend_dist_dir):
    assets_dir = os.path.join(frontend_dist_dir, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="static_assets")
    app.mount("/app", StaticFiles(directory=frontend_dist_dir, html=True), name="frontend")


