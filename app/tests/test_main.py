"""Tests for main FastAPI application."""

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app


@pytest.fixture
def test_env(monkeypatch):
    """Set up test environment."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("DOCS_DIR", str(tmppath / "docs"))
        monkeypatch.setenv("INDEX_DIR", str(tmppath / "index"))
        monkeypatch.setenv("METADATA_DB", str(tmppath / "test.db"))
        monkeypatch.setenv(
            "ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173"
        )

        # Clear settings cache
        get_settings.cache_clear()

        yield tmppath


@pytest.fixture
def client(test_env):
    """Create test client."""
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "ai-business-knowledge-assistant"
    assert "version" in data


def test_app_has_cors_middleware(client):
    """Test that CORS middleware is configured."""
    # Make a preflight OPTIONS request to verify CORS middleware is active
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    # Preflight should return 200 and include CORS headers
    assert response.status_code == 200
    # CORS middleware is active if credentials header is present
    assert "access-control-allow-credentials" in response.headers


def test_openapi_docs_available(client):
    """Test that OpenAPI documentation is available."""
    response = client.get("/docs")
    assert response.status_code == 200

    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data["info"]["title"] == "AI Business Knowledge Assistant"
