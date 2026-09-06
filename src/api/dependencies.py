"""
FastAPI dependency providers.
"""
from __future__ import annotations

from src.ingestion.index_builder import get_qdrant_client
from src.managers import registry


def get_registry():
    return registry


def get_qdrant():
    return get_qdrant_client()
