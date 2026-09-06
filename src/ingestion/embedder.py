"""
Embedder implementations with SQLite cache.
Cache key format: "{provider}|{model}|{sha256(text)}"
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import sqlite3
from typing import List, Optional

from src.config import settings
from src.managers import registry

logger = logging.getLogger(__name__)


class EmbeddingCache:
    """SQLite-backed persistent embedding cache."""

    def __init__(self, db_path: str = settings.EMBEDDING_CACHE_DB):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    cache_key  TEXT PRIMARY KEY,
                    embedding  TEXT NOT NULL
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def _key(self, provider: str, model: str, text: str) -> str:
        text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return f"{provider}|{model}|{text_hash}"

    def get(self, provider: str, model: str, text: str) -> Optional[List[float]]:
        key = self._key(provider, model, text)
        conn = sqlite3.connect(self.db_path)
        try:
            row = conn.execute(
                "SELECT embedding FROM cache WHERE cache_key = ?", (key,)
            ).fetchone()
            return json.loads(row[0]) if row else None
        finally:
            conn.close()

    def set(self, provider: str, model: str, text: str, embedding: List[float]) -> None:
        key = self._key(provider, model, text)
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                "INSERT OR REPLACE INTO cache (cache_key, embedding) VALUES (?, ?)",
                (key, json.dumps(embedding))
            )
            conn.commit()
        finally:
            conn.close()

    def size(self) -> int:
        conn = sqlite3.connect(self.db_path)
        try:
            row = conn.execute("SELECT COUNT(*) FROM cache").fetchone()
            return row[0] if row else 0
        finally:
            conn.close()


_cache = EmbeddingCache()


class BaseEmbedder:
    provider: str = "base"
    model_name: str = "unknown"

    def embed(self, texts: List[str]) -> List[List[float]]:
        results: List[Optional[List[float]]] = []
        missing_indices: List[int] = []
        missing_texts: List[str] = []

        for idx, text in enumerate(texts):
            cached = _cache.get(self.provider, self.model_name, text)
            if cached is not None:
                results.append(cached)
            else:
                results.append(None)  # type: ignore[arg-type]
                missing_indices.append(idx)
                missing_texts.append(text)

        if missing_texts:
            logger.debug("Embedding %d texts (cache miss)", len(missing_texts))
            computed = self._embed_batch(missing_texts)
            for idx, text, vec in zip(missing_indices, missing_texts, computed):
                results[idx] = vec
                _cache.set(self.provider, self.model_name, text, vec)

        return results  # type: ignore[return-value]

    def embed_query(self, text: str) -> List[float]:
        return self.embed([text])[0]

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError


class HuggingFaceEmbedder(BaseEmbedder):
    provider = "huggingface"

    def __init__(self, model_name: str = settings.HF_EMBEDDING_MODEL):
        from sentence_transformers import SentenceTransformer
        self.model_name = model_name
        self._model = SentenceTransformer(model_name)
        logger.info("HuggingFaceEmbedder loaded model '%s'.", model_name)

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        vecs = self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return vecs.tolist()


def _gemini_embedding_values(response) -> List[float]:
    embeddings = getattr(response, "embeddings", None)
    if embeddings:
        first = embeddings[0]
        values = getattr(first, "values", None)
        if values is not None:
            return list(values)
    embedding = getattr(response, "embedding", None)
    if embedding is not None:
        values = getattr(embedding, "values", None)
        if values is not None:
            return list(values)
        if isinstance(embedding, (list, tuple)):
            return list(embedding)
    raise RuntimeError("Gemini embed_content returned no embedding values.")


class GeminiEmbedder(BaseEmbedder):
    provider = "gemini"

    def __init__(self, model_name: str = settings.GEMINI_EMBEDDING_MODEL):
        if not settings.gemini_configured:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        from google import genai
        self.model_name = model_name
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        logger.info("GeminiEmbedder using model '%s'.", model_name)

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        embeddings: List[List[float]] = []
        for text in texts:
            response = self._client.models.embed_content(model=self.model_name, contents=text)
            embeddings.append(_gemini_embedding_values(response))
        return embeddings


class OllamaEmbedder(BaseEmbedder):
    provider = "ollama"

    def __init__(self, model_name: str = settings.OLLAMA_EMBEDDING_MODEL):
        import ollama
        self.model_name = model_name
        self._client = ollama.Client(host=settings.OLLAMA_BASE_URL)
        logger.info("OllamaEmbedder using model '%s'.", model_name)

    def _one_embedding(self, text: str) -> List[float]:
        if hasattr(self._client, "embed"):
            try:
                res = self._client.embed(model=self.model_name, input=text)
                vecs = getattr(res, "embeddings", None)
                if vecs:
                    return list(vecs[0])
                if isinstance(res, dict) and res.get("embeddings"):
                    return list(res["embeddings"][0])
            except Exception as exc:
                logger.debug("Ollama embed() failed, falling back to embeddings(): %s", exc)
        res = self._client.embeddings(model=self.model_name, prompt=text)
        if isinstance(res, dict):
            return list(res["embedding"])
        return list(getattr(res, "embedding"))

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self._one_embedding(text) for text in texts]


def get_cache() -> EmbeddingCache:
    return _cache


# Register implementations (no OpenAI)
registry.register_embedder("huggingface", HuggingFaceEmbedder)
registry.register_embedder("gemini", GeminiEmbedder)
registry.register_embedder("ollama", OllamaEmbedder)
