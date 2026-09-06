"""
Application settings loaded from environment / .env file.
All secrets are Optional – missing keys degrade gracefully, never raise at import.
Generators: ollama | gemini. Embedders: huggingface | ollama | gemini.
"""
from typing import List, Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


_REMOVED_PROVIDERS = {"openai"}


class Settings(BaseSettings):
    # ── App ────────────────────────────────────────────────────────────────────
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    REQUEST_TIMEOUT_S: int = 60

    # ── Manager Selectors ──────────────────────────────────────────────────────
    READER_PROVIDER: str = "llamaindex"
    CHUNKER_PROVIDER: str = "sentence"          # sentence | markdown
    EMBEDDER_PROVIDER: str = "huggingface"       # huggingface | ollama | gemini
    RETRIEVER_PROVIDER: str = "hybrid"           # hybrid | dense | sparse
    GENERATOR_PROVIDER: str = "ollama"           # ollama | gemini

    # ── Vector Store (Qdrant) ─────────────────────────────────────────────────
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION: str = "support_docs"
    QDRANT_FALLBACK_MEMORY: bool = True          # auto-fallback to persistent local disk or :memory:
    QDRANT_STORAGE_PATH: str = "data/qdrant_storage"

    # ── Embedding ─────────────────────────────────────────────────────────────
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    HF_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"

    # ── Generation ────────────────────────────────────────────────────────────
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_GENERATOR_MODEL: str = "llama3.2"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_GENERATOR_MODEL: str = "gemini-2.5-flash"

    # ── Evaluation Judge ─────────────────────────────────────────────────────
    EVAL_JUDGE_PROVIDER: str = "ollama"          # ollama | gemini
    EVAL_JUDGE_MODEL: str = "llama3.2"

    # ── Retrieval Knobs ──────────────────────────────────────────────────────
    DENSE_TOP_K: int = 10
    SPARSE_TOP_K: int = 10
    FINAL_TOP_K: int = 6
    RRF_K: int = 60
    MIN_RELEVANCE_SCORE: float = 0.15

    # ── Chunking ─────────────────────────────────────────────────────────────
    CHUNK_STRATEGY: str = "sentence"
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 120

    # ── Agent ────────────────────────────────────────────────────────────────
    MAX_AGENT_RETRIES: int = 2
    GROUNDEDNESS_THRESHOLD: float = 0.75

    # ── CORS ─────────────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # ── Storage Paths ────────────────────────────────────────────────────────
    BM25_INDEX_PATH: str = "data/bm25.pkl"
    EMBEDDING_CACHE_DB: str = "data/embeddings_cache.db"
    RAW_DOCS_DIR: str = "data/raw_docs"
    REPORTS_DIR: str = "data/reports"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _drop_removed_providers(self):
        """Map leftover OpenAI env values to supported local/cloud providers."""
        if self.GENERATOR_PROVIDER.lower() in _REMOVED_PROVIDERS:
            self.GENERATOR_PROVIDER = "ollama"
        if self.EMBEDDER_PROVIDER.lower() in _REMOVED_PROVIDERS:
            self.EMBEDDER_PROVIDER = "huggingface"
        if self.EVAL_JUDGE_PROVIDER.lower() in _REMOVED_PROVIDERS:
            self.EVAL_JUDGE_PROVIDER = "ollama"
        if self.GENERATOR_PROVIDER.lower() == "gemini" and not self.GEMINI_API_KEY:
            # Keep the selection; health/UI will show NOT_CONFIGURED.
            pass
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def gemini_configured(self) -> bool:
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY.strip())


settings = Settings()
