"""
GeneratorManager — picks active generator from env, ensures all implementations
are registered by importing their modules.
"""
from __future__ import annotations

# Side-effect imports to populate registry (Gemini + Ollama only)
import src.generators.ollama_generator   # noqa: F401
import src.generators.gemini_generator   # noqa: F401

from src.managers import registry


def get_generator():
    """Return the active generator instance (lazy-cached in registry)."""
    return registry.get_generator()


__all__ = ["get_generator", "registry"]
