"""
Chunker implementations — ChunkerManager stage.
Two strategies: sentence-aware and markdown-header-aware.
Both produce Chunk objects with the full metadata required by the spec.
"""
from __future__ import annotations

import re
import uuid
from typing import List, Optional

from pydantic import BaseModel, Field

from src.ingestion.loaders import Document
from src.managers import registry


class Chunk(BaseModel):
    chunk_id: str
    content: str
    # Document-level metadata
    doc_title: str
    source_file: str
    file_name: str = ""
    file_path: str = ""
    document_type: str = "unknown"
    # Position metadata
    page: int = 0
    section: str = "General"
    section_heading: str = "General"    # alias for section (kept for compat)
    heading: str = ""
    # Reference
    url: Optional[str] = None
    # Catch-all
    metadata: dict = Field(default_factory=dict)


class BaseChunker:
    def split_documents(self, documents: List[Document]) -> List[Chunk]:
        raise NotImplementedError


class SentenceChunker(BaseChunker):
    """
    Splits text on sentence boundaries, accumulating up to chunk_size words.
    Tracks markdown headings to populate section metadata.
    """

    def __init__(self, chunk_size: int = 800, overlap: int = 120):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_documents(self, documents: List[Document]) -> List[Chunk]:
        from src.config import settings
        chunk_size = self.chunk_size or settings.CHUNK_SIZE
        overlap = self.overlap or settings.CHUNK_OVERLAP

        chunks: List[Chunk] = []
        for doc in documents:
            sentences = re.split(r'(?<=[.!?])\s+', doc.content)
            current_words: List[str] = []
            current_section = doc.metadata.get("section", "General")
            current_heading = current_section

            for sentence in sentences:
                # Track heading changes within the text
                if sentence.strip().startswith("#"):
                    for line in sentence.strip().split("\n"):
                        if line.startswith("## "):
                            current_section = line.lstrip("# ").strip()
                            current_heading = current_section
                        elif line.startswith("# "):
                            current_heading = line.lstrip("# ").strip()

                sentence_words = sentence.split()
                if len(current_words) + len(sentence_words) > chunk_size:
                    if current_words:
                        chunks.append(self._make_chunk(doc, current_words, current_section, current_heading))
                    overlap_words = current_words[-overlap:] if len(current_words) > overlap else current_words
                    current_words = overlap_words + sentence_words
                else:
                    current_words.extend(sentence_words)

            if current_words:
                chunks.append(self._make_chunk(doc, current_words, current_section, current_heading))

        return chunks

    def _make_chunk(self, doc: Document, words: List[str], section: str, heading: str) -> Chunk:
        text = " ".join(words)
        chunk_id = f"{doc.source_file}_{uuid.uuid4().hex[:8]}"
        return Chunk(
            chunk_id=chunk_id,
            content=text,
            doc_title=doc.title,
            source_file=doc.source_file,
            file_name=doc.file_name or doc.source_file,
            file_path=doc.file_path,
            document_type=doc.document_type,
            page=0,
            section=section,
            section_heading=section,
            heading=heading,
            url=doc.url,
            metadata={**doc.metadata, "chunk_strategy": "sentence"},
        )


class MarkdownChunker(BaseChunker):
    """
    Splits markdown documents on header boundaries (#, ##, ###).
    Each section becomes one chunk, respecting max size by word-count split.
    """

    def __init__(self, max_words: int = 800):
        self.max_words = max_words

    def split_documents(self, documents: List[Document]) -> List[Chunk]:
        from src.config import settings
        max_words = self.max_words or settings.CHUNK_SIZE

        chunks: List[Chunk] = []
        for doc in documents:
            sections = re.split(r'\n(?=#{1,3}\s)', doc.content)
            for section_text in sections:
                section_text = section_text.strip()
                if not section_text:
                    continue

                lines = section_text.split("\n")
                heading = "General"
                if lines[0].startswith("#"):
                    heading = lines[0].lstrip("# ").strip()

                # Sub-split if section is too large
                words = section_text.split()
                if len(words) <= max_words:
                    chunks.append(self._make_chunk(doc, section_text, heading))
                else:
                    # sliding window over words
                    for i in range(0, len(words), max_words):
                        sub_text = " ".join(words[i:i + max_words])
                        chunks.append(self._make_chunk(doc, sub_text, heading))

        return chunks

    def _make_chunk(self, doc: Document, text: str, heading: str) -> Chunk:
        chunk_id = f"{doc.source_file}_{uuid.uuid4().hex[:8]}"
        return Chunk(
            chunk_id=chunk_id,
            content=text,
            doc_title=doc.title,
            source_file=doc.source_file,
            file_name=doc.file_name or doc.source_file,
            file_path=doc.file_path,
            document_type=doc.document_type,
            page=0,
            section=heading,
            section_heading=heading,
            heading=heading,
            url=doc.url,
            metadata={**doc.metadata, "chunk_strategy": "markdown"},
        )


# Register implementations
registry.register_chunker("sentence", SentenceChunker)
registry.register_chunker("markdown", MarkdownChunker)
