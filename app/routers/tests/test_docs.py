"""Tests for document management endpoints."""

import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def mock_repo():
    """Mock document repository."""
    repo = MagicMock()
    repo.create = AsyncMock()
    repo.list_all = AsyncMock(return_value=[])
    repo.get_by_id = AsyncMock(return_value=None)
    repo.update_index_status = AsyncMock()
    return repo


@pytest.fixture
def mock_rag():
    """Mock RAG pipeline."""
    rag = MagicMock()
    rag.index_document = AsyncMock(return_value=10)
    return rag


@pytest.fixture
def client(mock_repo, mock_rag):
    """Create test client with mocked dependencies."""
    from app.deps import get_document_repository, get_rag_pipeline

    app.dependency_overrides[get_document_repository] = lambda: mock_repo
    app.dependency_overrides[get_rag_pipeline] = lambda: mock_rag

    yield TestClient(app)

    # Clean up
    app.dependency_overrides.clear()


def test_upload_document_success(client, mock_repo, mock_rag):
    """Test successful document upload."""
    file_content = b"Test document content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}

    response = client.post("/api/v1/docs/upload", files=files)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["status"] == "success"
    assert data["filename"] == "test.txt"
    assert "doc_id" in data
    assert "10 chunks" in data["message"]


def test_upload_pdf(client, mock_repo, mock_rag):
    """Test uploading PDF file."""
    files = {"file": ("document.pdf", BytesIO(b"PDF content"), "application/pdf")}

    response = client.post("/api/v1/docs/upload", files=files)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["filename"] == "document.pdf"


def test_upload_unsupported_type(client, mock_repo, mock_rag):
    """Test uploading unsupported file type."""
    files = {"file": ("test.exe", BytesIO(b"content"), "application/exe")}

    response = client.post("/api/v1/docs/upload", files=files)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Unsupported file type" in response.json()["detail"]


def test_upload_no_filename(client, mock_repo, mock_rag):
    """Test upload with no filename."""
    files = {"file": ("", BytesIO(b"content"), "text/plain")}

    response = client.post("/api/v1/docs/upload", files=files)

    # FastAPI returns 422 for validation errors (Unprocessable Entity)
    # which is semantically correct for this case
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_upload_indexing_failure(client, mock_repo, mock_rag):
    """Test upload when indexing fails."""
    mock_rag.index_document.side_effect = Exception("Indexing error")

    files = {"file": ("test.txt", BytesIO(b"content"), "text/plain")}

    response = client.post("/api/v1/docs/upload", files=files)

    # Should still return 201 but with partial status
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["status"] == "partial"
    assert "indexing failed" in data["message"].lower()


def test_list_documents_empty(client, mock_repo):
    """Test listing documents when none exist."""
    mock_repo.list_all.return_value = []

    response = client.get("/api/v1/docs")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_list_documents_with_data(client, mock_repo):
    """Test listing documents with data."""
    from datetime import UTC, datetime

    from app.storage.models import DocumentMetadata

    mock_docs = [
        DocumentMetadata(
            doc_id=uuid4(),
            filename="test1.pdf",
            original_filename="test1.pdf",
            file_type="pdf",
            file_size=1024,
            upload_date=datetime.now(UTC),
            is_indexed=True,
        ),
        DocumentMetadata(
            doc_id=uuid4(),
            filename="test2.txt",
            original_filename="test2.txt",
            file_type="txt",
            file_size=512,
            upload_date=datetime.now(UTC),
            is_indexed=False,
        ),
    ]
    mock_repo.list_all.return_value = mock_docs

    response = client.get("/api/v1/docs")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    assert data[0]["filename"] == "test1.pdf"
    assert data[1]["filename"] == "test2.txt"


def test_list_documents_pagination(client, mock_repo):
    """Test pagination parameters."""
    response = client.get("/api/v1/docs?skip=10&limit=50")

    assert response.status_code == status.HTTP_200_OK
    mock_repo.list_all.assert_called_once_with(skip=10, limit=50)


def test_list_documents_invalid_skip(client, mock_repo):
    """Test invalid skip parameter."""
    response = client.get("/api/v1/docs?skip=-1")

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_list_documents_invalid_limit(client, mock_repo):
    """Test invalid limit parameter."""
    response = client.get("/api/v1/docs?limit=0")

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    response = client.get("/api/v1/docs?limit=2000")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_get_document_success(client, mock_repo):
    """Test getting document by ID."""
    from datetime import UTC, datetime

    from app.storage.models import DocumentMetadata

    doc_id = uuid4()
    mock_doc = DocumentMetadata(
        doc_id=doc_id,
        filename="test.pdf",
        original_filename="test.pdf",
        file_type="pdf",
        file_size=1024,
        upload_date=datetime.now(UTC),
        is_indexed=True,
    )
    mock_repo.get_by_id.return_value = mock_doc

    response = client.get(f"/api/v1/docs/{doc_id}")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert data["doc_id"] == str(doc_id)


def test_get_document_not_found(client, mock_repo):
    """Test getting non-existent document."""
    doc_id = uuid4()
    mock_repo.get_by_id.return_value = None

    response = client.get(f"/api/v1/docs/{doc_id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_document_invalid_id(client, mock_repo):
    """Test getting document with invalid ID format."""
    response = client.get("/api/v1/docs/invalid-id")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Invalid document ID" in response.json()["detail"]
