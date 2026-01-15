"""Tests for Q&A API endpoints."""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.main import app
from app.storage.models import AnswerResponse, SourceReference


@pytest.fixture
def mock_rag():
    """Mock RAG pipeline."""
    rag = MagicMock()
    rag.ask = AsyncMock()
    return rag


@pytest.fixture
def client(mock_rag):
    """Create test client with mocked RAG pipeline."""
    from app.deps import get_rag_pipeline

    app.dependency_overrides[get_rag_pipeline] = lambda: mock_rag

    yield TestClient(app)

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_answer():
    """Sample answer response."""
    return AnswerResponse(
        answer="Employees are entitled to 15 days of paid vacation per year.",
        sources=[
            SourceReference(
                doc_id=uuid4(),
                doc_name="policy.pdf",
                chunk_text="Annual leave policy: 15 days paid vacation...",
                page_number=5,
                relevance_score=0.92,
            ),
            SourceReference(
                doc_id=uuid4(),
                doc_name="handbook.pdf",
                chunk_text="Vacation time is accrued monthly...",
                page_number=12,
                relevance_score=0.85,
            ),
        ],
        processing_time=1.23,
    )


def test_ask_question_success(client, mock_rag, sample_answer):
    """Test successful question answering."""
    mock_rag.ask.return_value = sample_answer

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the vacation policy?"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "answer" in data
    assert data["answer"] == sample_answer.answer
    assert len(data["sources"]) == 2
    assert data["sources"][0]["doc_name"] == "policy.pdf"
    assert "processing_time" in data
    assert data["processing_time"] > 0


def test_ask_question_with_doc_filter(client, mock_rag, sample_answer):
    """Test question with document ID filter."""
    mock_rag.ask.return_value = sample_answer
    doc_id = uuid4()

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the vacation policy?",
            "doc_ids": [str(doc_id)],
        },
    )

    assert response.status_code == status.HTTP_200_OK
    mock_rag.ask.assert_called_once()
    call_args = mock_rag.ask.call_args
    assert call_args.kwargs["doc_ids"] == [doc_id]


def test_ask_question_with_custom_top_k(client, mock_rag, sample_answer):
    """Test question with custom top_k."""
    mock_rag.ask.return_value = sample_answer

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the vacation policy?",
            "top_k": 10,
        },
    )

    assert response.status_code == status.HTTP_200_OK
    mock_rag.ask.assert_called_once()
    call_args = mock_rag.ask.call_args
    assert call_args.kwargs["top_k"] == 10


def test_ask_question_empty_question(client, mock_rag):
    """Test with empty question."""
    response = client.post(
        "/api/v1/qa/ask",
        json={"question": ""},
    )

    # Pydantic validation catches empty string (min_length=1)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_ask_question_whitespace_only(client, mock_rag):
    """Test with whitespace-only question."""
    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "   \n\t  "},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "empty" in response.json()["detail"].lower()


def test_ask_question_missing_question_field(client, mock_rag):
    """Test with missing question field."""
    response = client.post(
        "/api/v1/qa/ask",
        json={},
    )

    # Pydantic validation error
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_ask_question_invalid_doc_ids(client, mock_rag):
    """Test with invalid document ID format."""
    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the policy?",
            "doc_ids": ["not-a-uuid"],
        },
    )

    # Pydantic validation error for invalid UUID
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_ask_question_invalid_top_k(client, mock_rag):
    """Test with invalid top_k value."""
    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the policy?",
            "top_k": 0,  # Must be >= 1
        },
    )

    # Pydantic validation error
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_ask_question_rag_error(client, mock_rag):
    """Test handling of RAG pipeline errors."""
    mock_rag.ask.side_effect = Exception("LLM API error")

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the vacation policy?"},
    )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "Failed to process question" in response.json()["detail"]


def test_ask_question_validation_error(client, mock_rag):
    """Test handling of validation errors from RAG."""
    mock_rag.ask.side_effect = ValueError("No documents indexed")

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the vacation policy?"},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "No documents indexed" in response.json()["detail"]


def test_ask_question_no_sources(client, mock_rag):
    """Test question when no relevant sources found."""
    empty_answer = AnswerResponse(
        answer="I don't have information to answer that question.",
        sources=[],
        processing_time=0.5,
    )
    mock_rag.ask.return_value = empty_answer

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the refund policy?"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["sources"]) == 0
    assert "don't have information" in data["answer"].lower()


def test_ask_question_long_question(client, mock_rag, sample_answer):
    """Test with very long question."""
    mock_rag.ask.return_value = sample_answer
    long_question = "What is the policy? " * 100  # ~2000 chars

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": long_question},
    )

    # Should still work (model has max_length validation)
    assert response.status_code in [
        status.HTTP_200_OK,
        status.HTTP_422_UNPROCESSABLE_ENTITY,
    ]


def test_ask_question_special_characters(client, mock_rag, sample_answer):
    """Test question with special characters."""
    mock_rag.ask.return_value = sample_answer

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What's the policy for @employees & contractors?"},
    )

    assert response.status_code == status.HTTP_200_OK


def test_ask_question_multiple_sources(client, mock_rag):
    """Test answer with multiple diverse sources."""
    doc_ids = [uuid4() for _ in range(5)]
    answer = AnswerResponse(
        answer="Based on multiple documents, the policy is...",
        sources=[
            SourceReference(
                doc_id=doc_id,
                doc_name=f"doc{i}.pdf",
                chunk_text=f"Relevant text from document {i}",
                page_number=i + 1,
                relevance_score=0.9 - (i * 0.1),
            )
            for i, doc_id in enumerate(doc_ids)
        ],
        processing_time=2.5,
    )
    mock_rag.ask.return_value = answer

    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the policy?"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["sources"]) == 5
    # Sources should be in relevance order
    assert (
        data["sources"][0]["relevance_score"] >= data["sources"][-1]["relevance_score"]
    )
