"""
Document loaders — ReaderManager implementations.
Each loader reads a directory and returns a list of Document objects with full metadata.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field

from src.managers import registry

logger = logging.getLogger(__name__)


class Document(BaseModel):
    content: str
    title: str
    source_file: str           # filename only, e.g. "billing.md"
    file_path: str = ""        # absolute/relative path
    file_name: str = ""        # same as source_file (kept for spec compat)
    document_type: str = "unknown"
    url: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class BaseReader:
    def load_data(self, directory_path: str) -> List[Document]:
        raise NotImplementedError


class LlamaIndexReader(BaseReader):
    """
    Uses LlamaIndex SimpleDirectoryReader.  Per-file errors are logged and
    skipped — never crash the whole ingestion run.
    """

    SUPPORTED_EXTS = [".md", ".txt", ".html", ".pdf"]

    def load_data(self, directory_path: str) -> List[Document]:
        from llama_index.core import SimpleDirectoryReader

        dir_path = Path(directory_path)
        if not dir_path.exists():
            logger.warning("Raw docs directory '%s' does not exist — returning empty.", directory_path)
            return []

        # Collect files first so we can do per-file error handling
        all_files = [
            p for p in dir_path.rglob("*")
            if p.suffix.lower() in self.SUPPORTED_EXTS and p.is_file()
        ]
        if not all_files:
            logger.warning("No supported files found in '%s'.", directory_path)
            return []

        documents: List[Document] = []
        for file_path in all_files:
            try:
                reader = SimpleDirectoryReader(
                    input_files=[str(file_path)],
                )
                llama_docs = reader.load_data()
                for d in llama_docs:
                    file_name = file_path.name
                    rel_path = str(file_path)
                    suffix = file_path.suffix.lower()
                    doc_type = {
                        ".md": "markdown", ".txt": "text",
                        ".html": "html", ".pdf": "pdf",
                    }.get(suffix, "unknown")

                    # Derive title: prefer first # heading in markdown
                    raw_text = d.text or ""
                    title = Path(file_name).stem.replace("_", " ").title()
                    lines = raw_text.strip().split("\n")
                    if lines and lines[0].startswith("# "):
                        title = lines[0].lstrip("# ").strip()

                    # Derive section heading from first ## heading
                    section = "General"
                    for line in lines:
                        if line.startswith("## "):
                            section = line.lstrip("# ").strip()
                            break

                    documents.append(Document(
                        content=raw_text,
                        title=title,
                        source_file=file_name,
                        file_path=rel_path,
                        file_name=file_name,
                        document_type=doc_type,
                        url=f"docs://{file_name}",
                        metadata={
                            "file_path": rel_path,
                            "file_name": file_name,
                            "file_size": file_path.stat().st_size,
                            "document_type": doc_type,
                            "section": section,
                        }
                    ))
                    logger.debug("Loaded: %s", file_name)
            except Exception as exc:
                logger.error("Skipping '%s' due to error: %s", file_path, exc)
                continue

        logger.info("Loaded %d documents from '%s'.", len(documents), directory_path)
        return documents


# Register implementations
registry.register_reader("llamaindex", LlamaIndexReader)
