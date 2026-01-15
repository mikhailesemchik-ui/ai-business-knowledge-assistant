"""Tests for API key authentication."""

from unittest.mock import patch

import pytest
from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient

from app.api.auth import verify_api_key


@pytest.fixture
def app_with_protected_endpoint():
    """Create a test app with a protected endpoint."""
    app = FastAPI()

    @app.get("/protected", dependencies=[Depends(verify_api_key)])
    async def protected_endpoint():
        return {"status": "success"}

    return app


@pytest.fixture
def client(app_with_protected_endpoint):
    """Create a test client."""
    return TestClient(app_with_protected_endpoint)


class TestVerifyApiKey:
    """Tests for the verify_api_key dependency."""

    def test_protected_endpoint_returns_401_without_api_key(self, client):
        """Test that protected endpoints return 401 without an API key."""
        with patch("app.api.auth.get_settings") as mock_settings:
            mock_settings.return_value.api_secret_key = "test-secret-key"

            response = client.get("/protected")

            assert response.status_code == 401
            assert response.json()["detail"] == "Missing API key"

    def test_protected_endpoint_returns_401_with_invalid_key(self, client):
        """Test that protected endpoints return 401 with an invalid API key."""
        with patch("app.api.auth.get_settings") as mock_settings:
            mock_settings.return_value.api_secret_key = "test-secret-key"

            response = client.get(
                "/protected",
                headers={"X-API-Key": "wrong-key"},
            )

            assert response.status_code == 401
            assert response.json()["detail"] == "Invalid API key"

    def test_protected_endpoint_succeeds_with_valid_key(self, client):
        """Test that protected endpoints work with a valid API key."""
        with patch("app.api.auth.get_settings") as mock_settings:
            mock_settings.return_value.api_secret_key = "test-secret-key"

            response = client.get(
                "/protected",
                headers={"X-API-Key": "test-secret-key"},
            )

            assert response.status_code == 200
            assert response.json() == {"status": "success"}

    def test_returns_500_when_api_key_not_configured(self, client):
        """Test that endpoints return 500 when API key is not configured."""
        with patch("app.api.auth.get_settings") as mock_settings:
            mock_settings.return_value.api_secret_key = None

            response = client.get(
                "/protected",
                headers={"X-API-Key": "any-key"},
            )

            assert response.status_code == 500
            assert response.json()["detail"] == "API authentication not configured"

    def test_api_key_header_is_case_sensitive(self, client):
        """Test that the API key comparison is case-sensitive."""
        with patch("app.api.auth.get_settings") as mock_settings:
            mock_settings.return_value.api_secret_key = "Test-Secret-Key"

            # Lowercase version should fail
            response = client.get(
                "/protected",
                headers={"X-API-Key": "test-secret-key"},
            )

            assert response.status_code == 401
            assert response.json()["detail"] == "Invalid API key"

            # Exact match should succeed
            response = client.get(
                "/protected",
                headers={"X-API-Key": "Test-Secret-Key"},
            )

            assert response.status_code == 200
