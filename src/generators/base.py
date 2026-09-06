"""
BaseGenerator — interface all generators must implement.
Supports both sync generate() and async agenerate() / astream().
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Optional

from src.ingestion.chunkers import Chunk


class BaseGenerator(ABC):
    """Abstract base class for all LLM generators."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        **kwargs,
    ) -> str:
        """Synchronous generation — must be implemented."""

    async def agenerate(
        self,
        prompt: str,
        system: Optional[str] = None,
        **kwargs,
    ) -> str:
        """Async generation — default wraps sync version."""
        import asyncio
        return await asyncio.get_event_loop().run_in_executor(
            None, lambda: self.generate(prompt, system, **kwargs)
        )

    async def astream(
        self,
        prompt: str,
        system: Optional[str] = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Async streaming — default yields full result in one chunk."""
        result = await self.agenerate(prompt, system, **kwargs)
        yield result

    # ─── Utility helpers ──────────────────────────────────────────────────────

    def format_context(self, chunks: List[Chunk]) -> str:
        parts = []
        for idx, chunk in enumerate(chunks, start=1):
            parts.append(
                f"--- CONTEXT BLOCK [{idx}] ---\n"
                f"Source: {chunk.doc_title} ({chunk.source_file})\n"
                f"Section: {chunk.section_heading}\n"
                f"Content:\n{chunk.content}\n"
            )
        return "\n".join(parts)

    def build_prompt(self, user_query: str, chunks: List[Chunk]) -> str:
        context = self.format_context(chunks)
        return (
            f"Retrieved Context:\n{context}\n\n"
            f"User Question: {user_query}\n"
            f"Answer:"
        )
