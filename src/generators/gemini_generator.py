"""Gemini generator — lazy init; disabled when API key not configured."""
from __future__ import annotations

import logging
from typing import Any, AsyncIterator, Optional

from src.config import settings
from src.generators.base import BaseGenerator
from src.managers import registry

logger = logging.getLogger(__name__)


def _response_text(response: Any) -> str:
    text = getattr(response, "text", None)
    if text:
        return text
    candidates = getattr(response, "candidates", None) or []
    for cand in candidates:
        content = getattr(cand, "content", None)
        parts = getattr(content, "parts", None) if content is not None else None
        if not parts:
            continue
        bits = [getattr(p, "text", "") or "" for p in parts]
        joined = "".join(bits).strip()
        if joined:
            return joined
    return ""


class GeminiGenerator(BaseGenerator):
    def __init__(self, model_name: str = settings.GEMINI_GENERATOR_MODEL) -> None:
        if not settings.gemini_configured:
            raise RuntimeError(
                "GEMINI_API_KEY is not configured. "
                "Set it in .env or switch GENERATOR_PROVIDER=ollama."
            )
        from google import genai
        from google.genai import types
        self.model_name = model_name
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self._types = types
        logger.info("GeminiGenerator ready (model=%s).", model_name)

    def _config(self, system: Optional[str], **kwargs):
        cfg: dict[str, Any] = {
            "temperature": kwargs.get("temperature", 0.2),
            "max_output_tokens": kwargs.get("max_tokens", 2048),
        }
        if system:
            cfg["system_instruction"] = system
        return self._types.GenerateContentConfig(**cfg)

    def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        try:
            response = self._client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self._config(system, **kwargs),
            )
            return _response_text(response)
        except Exception as exc:
            logger.error("GeminiGenerator.generate failed: %s", exc)
            raise

    async def astream(
        self, prompt: str, system: Optional[str] = None, **kwargs
    ) -> AsyncIterator[str]:
        try:
            stream = self._client.models.generate_content_stream(
                model=self.model_name,
                contents=prompt,
                config=self._config(system, **kwargs),
            )
            for chunk in stream:
                text = _response_text(chunk)
                if text:
                    yield text
        except Exception as exc:
            logger.error("GeminiGenerator.astream failed: %s", exc)
            raise


registry.register_generator("gemini", GeminiGenerator)
