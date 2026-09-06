"""
Ollama generator — local, no API key required.
Compatible with both dict and typed SDK responses.
"""
from __future__ import annotations

import logging
from typing import Any, AsyncIterator, Optional

from src.config import settings
from src.generators.base import BaseGenerator
from src.managers import registry

logger = logging.getLogger(__name__)

_UNAVAILABLE_MSG = (
    "Local generation provider unavailable. "
    "Start Ollama (`ollama serve`) and pull a model (`ollama pull llama3.2`), "
    "or switch GENERATOR_PROVIDER=gemini with GEMINI_API_KEY set."
)


def _message_content(response: Any) -> str:
    if response is None:
        return ""
    if isinstance(response, dict):
        message = response.get("message") or {}
        if isinstance(message, dict):
            return message.get("content") or ""
        return getattr(message, "content", "") or ""
    message = getattr(response, "message", None)
    if message is None:
        return ""
    if isinstance(message, dict):
        return message.get("content") or ""
    return getattr(message, "content", "") or ""


class OllamaGenerator(BaseGenerator):
    def __init__(
        self,
        model_name: str = settings.OLLAMA_GENERATOR_MODEL or settings.OLLAMA_MODEL,
        base_url: str = settings.OLLAMA_BASE_URL,
    ) -> None:
        import ollama
        self.model_name = model_name
        self._client = ollama.Client(host=base_url)
        try:
            self._client.list()
            logger.info("OllamaGenerator ready (model=%s, url=%s).", model_name, base_url)
        except Exception as exc:
            logger.warning("Ollama not reachable at %s: %s", base_url, exc)

    def generate(self, prompt: str, system: Optional[str] = None, **kwargs) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        try:
            response = self._client.chat(
                model=self.model_name,
                messages=messages,
                options={"temperature": kwargs.get("temperature", 0.2)},
            )
            return _message_content(response)
        except Exception as exc:
            logger.error("OllamaGenerator.generate failed: %s", exc)
            return _UNAVAILABLE_MSG

    async def astream(
        self, prompt: str, system: Optional[str] = None, **kwargs
    ) -> AsyncIterator[str]:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        try:
            stream = self._client.chat(
                model=self.model_name,
                messages=messages,
                stream=True,
                options={"temperature": kwargs.get("temperature", 0.2)},
            )
            for chunk in stream:
                delta = _message_content(chunk)
                if delta:
                    yield delta
        except Exception as exc:
            logger.error("OllamaGenerator.astream failed: %s", exc)
            yield _UNAVAILABLE_MSG


registry.register_generator("ollama", OllamaGenerator)
