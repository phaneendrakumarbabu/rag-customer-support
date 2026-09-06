"""
Document management routes.
POST /api/documents/ingest — upload + ingest file(s)
GET  /api/documents        — list indexed documents
DELETE /api/documents/{id} — remove document (rebuild index)
"""
from __future__ import annotations

import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse

from src.api.schemas import DeleteResponse, DocumentInfo, IngestResponse
from src.config import settings
from src.ingestion.index_builder import build_index, load_bm25

logger = logging.getLogger(__name__)
router = APIRouter()

ALLOWED_EXTENSIONS = {".md", ".txt", ".html", ".pdf"}
MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


def _sanitize_filename(name: str) -> str:
    """Strip directory traversal and invalid chars."""
    safe = Path(name).name
    safe = "".join(c for c in safe if c.isalnum() or c in "._- ")
    return safe or "upload"


@router.post("/api/documents/ingest", response_model=IngestResponse, tags=["documents"])
async def ingest_documents(files: List[UploadFile] = File(...)):
    raw_docs_dir = Path(settings.RAW_DOCS_DIR)
    raw_docs_dir.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []

    for upload in files:
        original_name = upload.filename or "upload"
        ext = Path(original_name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File '{original_name}' has unsupported extension '{ext}'. "
                       f"Allowed: {ALLOWED_EXTENSIONS}",
            )
        safe_name = _sanitize_filename(original_name)
        dest = raw_docs_dir / safe_name

        content = await upload.read()
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"File '{safe_name}' exceeds max size of {MAX_UPLOAD_BYTES // (1024*1024)}MB.",
            )

        with open(dest, "wb") as f:
            f.write(content)
        saved.append(safe_name)
        logger.info("Saved uploaded file: %s", dest)

    if not saved:
        raise HTTPException(status_code=400, detail="No valid files uploaded.")

    try:
        doc_count, chunk_count = build_index()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Index build failed: {exc}")

    return IngestResponse(
        status="success",
        message=f"Uploaded {len(saved)} file(s), indexed {doc_count} docs into {chunk_count} chunks.",
        doc_count=doc_count,
        chunk_count=chunk_count,
    )


@router.post("/api/documents/ingest/rebuild", response_model=IngestResponse, tags=["documents"])
async def rebuild_index():
    """Re-index all documents in raw_docs directory."""
    try:
        doc_count, chunk_count = build_index()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Index build failed: {exc}")
    return IngestResponse(
        status="success",
        message=f"Re-indexed {doc_count} docs into {chunk_count} chunks.",
        doc_count=doc_count,
        chunk_count=chunk_count,
    )


@router.get("/api/documents", response_model=List[DocumentInfo], tags=["documents"])
async def list_documents():
    raw_docs_dir = Path(settings.RAW_DOCS_DIR)
    if not raw_docs_dir.exists():
        return []

    # Build chunk count map from BM25 index
    _, chunks = load_bm25()
    chunk_counts: dict = {}
    for chunk in chunks:
        name = Path(chunk.file_name or chunk.source_file).name
        if name:
            chunk_counts[name] = chunk_counts.get(name, 0) + 1

    docs = []
    for f in sorted(raw_docs_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in ALLOWED_EXTENSIONS:
            docs.append(DocumentInfo(
                doc_id=str(uuid.uuid5(uuid.NAMESPACE_URL, str(f))),
                file_name=f.name,
                source_file=f.name,
                document_type=f.suffix.lstrip("."),
                chunk_count=chunk_counts.get(f.name, 0),
                file_size_bytes=f.stat().st_size,
                status="indexed" if f.name in chunk_counts else "not_indexed",
            ))
    return docs


@router.delete("/api/documents/{doc_id}", response_model=DeleteResponse, tags=["documents"])
async def delete_document(doc_id: str):
    raw_docs_dir = Path(settings.RAW_DOCS_DIR)
    # Find file matching doc_id
    target = None
    for f in raw_docs_dir.iterdir():
        if f.is_file():
            fid = str(uuid.uuid5(uuid.NAMESPACE_URL, str(f)))
            if fid == doc_id:
                target = f
                break

    if target is None:
        raise HTTPException(status_code=404, detail=f"Document '{doc_id}' not found.")

    target.unlink()
    logger.info("Deleted document: %s", target)

    # Rebuild index without the deleted file
    try:
        build_index()
    except Exception as exc:
        logger.warning("Index rebuild after delete failed: %s", exc)

    return DeleteResponse(
        status="success",
        message=f"Deleted '{target.name}' and rebuilt index.",
    )
