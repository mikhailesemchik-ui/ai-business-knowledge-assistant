"""Tests for application configuration."""

import os
from pathlib import Path

import pytest

from app.config import Settings, get_settings


def test_settings_default_values(monkeypatch):
    """Test that settings have correct default values."""
    # Clear any .env file loading to test defaults only
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    # Create settings without loading .env file
    settings = Settings(_env_file=None)

    assert settings.openai_model == "gpt-4-turbo-preview"
    assert settings.env == "development"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.chunk_size == 1000
    assert settings.chunk_overlap == 200
    assert settings.retrieval_top_k == 5
    assert settings.api_host == "0.0.0.0"
    assert settings.api_port == 8000


def test_settings_load_from_env(monkeypatch):
    """Test that settings load correctly from environment variables."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key-123")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4")
    monkeypatch.setenv("ENV", "production")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("CHUNK_SIZE", "500")

    # Clear cache
    get_settings.cache_clear()

    settings = get_settings()

    assert settings.openai_api_key == "sk-test-key-123"
    assert settings.openai_model == "gpt-4"
    assert settings.env == "production"
    assert settings.debug is True
    assert settings.chunk_size == 500


def test_settings_paths_are_path_objects():
    """Test that directory paths are Path objects."""
    os.environ["OPENAI_API_KEY"] = "test-key"

    settings = Settings()

    assert isinstance(settings.docs_dir, Path)
    assert isinstance(settings.index_dir, Path)


def test_get_settings_singleton():
    """Test that get_settings returns same instance (singleton)."""
    os.environ["OPENAI_API_KEY"] = "test-key"

    # Clear cache first
    get_settings.cache_clear()

    settings1 = get_settings()
    settings2 = get_settings()

    assert settings1 is settings2


def test_settings_validation_chunk_size():
    """Test chunk size validation."""
    os.environ["OPENAI_API_KEY"] = "test-key"
    os.environ["CHUNK_SIZE"] = "1500"

    settings = Settings()

    assert settings.chunk_size == 1500
