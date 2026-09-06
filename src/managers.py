"""
Manager registry — swappable stage implementations.
Each stage has: register(name, cls), get(name?) → instance.
Generator instances are cached (lazy-init); others are fresh per call.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional, Type

from src.config import settings

logger = logging.getLogger(__name__)


class ManagerRegistry:
    """Central registry for all pluggable pipeline stages."""

    def __init__(self) -> None:
        self._readers: Dict[str, Type] = {}
        self._chunkers: Dict[str, Type] = {}
        self._embedders: Dict[str, Type] = {}
        self._retrievers: Dict[str, Type] = {}
        self._generators: Dict[str, Type] = {}
        self._evaluators: Dict[str, Type] = {}

        # Active selections (read from env at startup, patchable at runtime)
        self.active_reader: str = settings.READER_PROVIDER
        self.active_chunker: str = settings.CHUNKER_PROVIDER
        self.active_embedder: str = settings.EMBEDDER_PROVIDER
        self.active_retriever: str = settings.RETRIEVER_PROVIDER
        self.active_generator: str = settings.GENERATOR_PROVIDER
        self.active_evaluator: str = settings.EVAL_JUDGE_PROVIDER

        # Lazy instance caches (models are expensive to load)
        self._generator_instances: Dict[str, Any] = {}
        self._embedder_instances: Dict[str, Any] = {}

    # ── Registration ──────────────────────────────────────────────────────────

    def register_reader(self, name: str, cls: Type) -> None:
        self._readers[name.lower()] = cls

    def register_chunker(self, name: str, cls: Type) -> None:
        self._chunkers[name.lower()] = cls

    def register_embedder(self, name: str, cls: Type) -> None:
        self._embedders[name.lower()] = cls

    def register_retriever(self, name: str, cls: Type) -> None:
        self._retrievers[name.lower()] = cls

    def register_generator(self, name: str, cls: Type) -> None:
        self._generators[name.lower()] = cls

    def register_evaluator(self, name: str, cls: Type) -> None:
        self._evaluators[name.lower()] = cls

    # ── Getters ───────────────────────────────────────────────────────────────

    def get_reader(self, name: Optional[str] = None):
        key = (name or self.active_reader).lower()
        if key not in self._readers:
            raise ValueError(f"Reader '{key}' not registered. Available: {list(self._readers)}")
        return self._readers[key]()

    def get_chunker(self, name: Optional[str] = None):
        key = (name or self.active_chunker).lower()
        if key not in self._chunkers:
            raise ValueError(f"Chunker '{key}' not registered. Available: {list(self._chunkers)}")
        return self._chunkers[key]()

    def get_embedder(self, name: Optional[str] = None):
        """Returns a cached embedder instance (lazy-init on first call)."""
        key = (name or self.active_embedder).lower()
        if key not in self._embedders:
            raise ValueError(f"Embedder '{key}' not registered. Available: {list(self._embedders)}")
        if key not in self._embedder_instances:
            try:
                self._embedder_instances[key] = self._embedders[key]()
            except Exception as exc:
                logger.warning("Embedder '%s' failed to initialise: %s", key, exc)
                if key != "huggingface" and "huggingface" in self._embedders:
                    logger.warning("Falling back to embedder provider 'huggingface'")
                    return self.get_embedder("huggingface")
                raise
        return self._embedder_instances[key]

    def invalidate_embedder_cache(self, name: Optional[str] = None) -> None:
        if name:
            self._embedder_instances.pop(name.lower(), None)
        else:
            self._embedder_instances.clear()

    def get_retriever(self, name: Optional[str] = None):
        key = (name or self.active_retriever).lower()
        if key not in self._retrievers:
            raise ValueError(f"Retriever '{key}' not registered. Available: {list(self._retrievers)}")
        return self._retrievers[key]()

    def get_generator(self, name: Optional[str] = None):
        """Returns a cached generator instance (lazy-init on first call)."""
        key = (name or self.active_generator).lower()
        if key not in self._generators:
            raise ValueError(f"Generator '{key}' not registered. Available: {list(self._generators)}")
        if key not in self._generator_instances:
            try:
                self._generator_instances[key] = self._generators[key]()
            except Exception as exc:
                logger.warning("Generator '%s' failed to initialise: %s", key, exc)
                if key != "ollama" and "ollama" in self._generators:
                    try:
                        logger.warning("Falling back to generator provider 'ollama'")
                        return self.get_generator("ollama")
                    except Exception as fallback_exc:
                        logger.warning("Fallback generator 'ollama' also failed: %s", fallback_exc)
                raise
        return self._generator_instances[key]

    def invalidate_generator_cache(self, name: Optional[str] = None) -> None:
        """Force re-init of cached generator on next call."""
        if name:
            self._generator_instances.pop(name.lower(), None)
        else:
            self._generator_instances.clear()

    def get_evaluator(self, name: Optional[str] = None):
        key = (name or self.active_evaluator).lower()
        if key not in self._evaluators:
            raise ValueError(f"Evaluator '{key}' not registered. Available: {list(self._evaluators)}")
        return self._evaluators[key]()

    # ── Config inspection ─────────────────────────────────────────────────────

    def get_pipeline_config(self) -> Dict[str, Any]:
        return {
            "reader":    {"selected": self.active_reader,    "available": list(self._readers)},
            "chunker":   {"selected": self.active_chunker,   "available": list(self._chunkers)},
            "embedder":  {"selected": self.active_embedder,  "available": list(self._embedders)},
            "retriever": {"selected": self.active_retriever, "available": list(self._retrievers)},
            "generator": {"selected": self.active_generator, "available": list(self._generators)},
            "evaluator": {"selected": self.active_evaluator, "available": list(self._evaluators)},
        }

    def set_active_providers(
        self,
        reader: Optional[str] = None,
        chunker: Optional[str] = None,
        embedder: Optional[str] = None,
        retriever: Optional[str] = None,
        generator: Optional[str] = None,
        evaluator: Optional[str] = None,
    ) -> None:
        def _set(current: str, value: str, store: dict, label: str) -> str:
            k = value.lower()
            if k not in store:
                raise ValueError(f"Invalid {label} '{value}'. Available: {list(store)}")
            return k

        if reader:
            self.active_reader = _set(self.active_reader, reader, self._readers, "reader")
        if chunker:
            self.active_chunker = _set(self.active_chunker, chunker, self._chunkers, "chunker")
        if embedder:
            new_emb = _set(self.active_embedder, embedder, self._embedders, "embedder")
            if new_emb != self.active_embedder:
                self.invalidate_embedder_cache(self.active_embedder)
            self.active_embedder = new_emb
        if retriever:
            self.active_retriever = _set(self.active_retriever, retriever, self._retrievers, "retriever")
        if generator:
            new_gen = _set(self.active_generator, generator, self._generators, "generator")
            if new_gen != self.active_generator:
                self.invalidate_generator_cache(self.active_generator)
            self.active_generator = new_gen
        if evaluator:
            self.active_evaluator = _set(self.active_evaluator, evaluator, self._evaluators, "evaluator")


registry = ManagerRegistry()
