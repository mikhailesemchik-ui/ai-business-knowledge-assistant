"""Tests for LLM client."""

from unittest.mock import MagicMock, patch

import pytest

from app.core.llm import LLMClient, get_llm_client


@pytest.fixture
def mock_chat_openai():
    """Mock ChatOpenAI."""
    with patch("app.core.llm.ChatOpenAI") as mock:
        instance = MagicMock()
        instance.invoke.return_value = MagicMock(content="Test response")
        instance.ainvoke.return_value = MagicMock(content="Async test response")
        instance.openai_api_key = "test-key"
        instance.model_name = "gpt-4"
        mock.return_value = instance
        yield mock


def test_llm_client_init(mock_chat_openai):
    """Test LLM client initialization."""
    client = LLMClient(api_key="test-key", model="gpt-4")

    assert client.llm is not None
    mock_chat_openai.assert_called_once()


def test_generate(mock_chat_openai):
    """Test synchronous generation."""
    client = LLMClient(api_key="test-key")
    prompt = "What is AI?"

    response = client.generate(prompt)

    assert response == "Test response"


@pytest.mark.asyncio
async def test_agenerate(mock_chat_openai):
    """Test asynchronous generation."""
    client = LLMClient(api_key="test-key")
    prompt = "What is AI?"

    # Mock ainvoke to return an awaitable
    async def mock_ainvoke(prompt):
        return MagicMock(content="Async test response")

    mock_chat_openai.return_value.ainvoke = mock_ainvoke

    response = await client.agenerate(prompt)

    assert response == "Async test response"


def test_generate_with_custom_temperature(mock_chat_openai):
    """Test generation with custom temperature."""
    client = LLMClient(api_key="test-key")

    response = client.generate("Test prompt", temperature=0.7)

    # Should create new instance with different temperature
    assert mock_chat_openai.call_count >= 2


def test_get_llm_client_singleton(mock_chat_openai):
    """Test that get_llm_client returns singleton."""
    # Clear cache
    get_llm_client.cache_clear()

    client1 = get_llm_client("test-key", "gpt-4")
    client2 = get_llm_client("test-key", "gpt-4")

    assert client1 is client2
