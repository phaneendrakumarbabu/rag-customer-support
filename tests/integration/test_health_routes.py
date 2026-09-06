"""Integration tests for multi-tier health check routes."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
import pytest

from src.api.main import app

client = TestClient(app)


def test_fast_health_check():
    """Verify GET /health returns 200 OK fast liveness payload."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "uptime_seconds" in data


def test_api_health_check_healthy():
    """Verify GET /api/health returns full dependency status."""
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["qdrant"] == "ok"
        assert data["ollama"] == "ok"


def test_api_health_detailed_check():
    """Verify GET /api/health/detailed returns detailed diagnostic breakdown."""
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        response = client.get("/api/health/detailed")
        assert response.status_code == 200
        data = response.json()
        assert "pipeline" in data
        assert "embedding_cache_size" in data
        assert "bm25_chunks" in data
