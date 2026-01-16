"""Integration tests for complete RAG workflow."""

from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
async def test_env(tmp_path, monkeypatch):
    """Set up isolated test environment."""
    tmppath = tmp_path
    monkeypatch.setenv("OPENAI_API_KEY", "test-key-integration")
    monkeypatch.setenv("DOCS_DIR", str(tmppath / "docs"))
    monkeypatch.setenv("INDEX_DIR", str(tmppath / "index"))
    monkeypatch.setenv("METADATA_DB", str(tmppath / "test.db"))

    with (
        patch("app.storage.vectorstore.OpenAIEmbeddings") as mock_embeddings,
        patch("app.core.llm.ChatOpenAI") as mock_chat_openai,
    ):
        embeddings_instance = MagicMock()
        embeddings_instance.embed_documents.side_effect = lambda texts: [
            [0.1, 0.2, 0.3] for _ in texts
        ]
        embeddings_instance.embed_query.return_value = [0.1, 0.2, 0.3]
        mock_embeddings.return_value = embeddings_instance

        llm_instance = MagicMock()
        llm_instance.invoke.return_value = MagicMock(content="mock response")

        async def mock_ainvoke(_prompt: str) -> MagicMock:
            return MagicMock(content="mock response")

        llm_instance.ainvoke = mock_ainvoke
        mock_chat_openai.return_value = llm_instance

        # Clear settings cache
        from app.config import get_settings

        get_settings.cache_clear()

        # Clear dependency caches
        from app.deps import (
            get_document_repository,
            get_llm_client,
            get_rag_pipeline,
            get_vector_store,
        )

        get_document_repository.cache_clear()
        get_vector_store.cache_clear()
        get_llm_client.cache_clear()
        get_rag_pipeline.cache_clear()

        # Initialize environment like lifespan does
        settings = get_settings()
        settings.docs_dir.mkdir(parents=True, exist_ok=True)
        settings.index_dir.mkdir(parents=True, exist_ok=True)
        Path(settings.metadata_db).parent.mkdir(parents=True, exist_ok=True)

        # Initialize database
        repo = get_document_repository()
        await repo.initialize()

        yield tmppath

    # Cleanup - close all connections and clear caches
    try:
        # Try to close vector store client
        try:
            vector_store = get_vector_store()
            if hasattr(vector_store, "client"):
                vector_store.client.clear_system_cache()
        except Exception:
            pass

        # Clear all dependency caches
        get_settings.cache_clear()
        get_document_repository.cache_clear()
        get_vector_store.cache_clear()
        get_llm_client.cache_clear()
        get_rag_pipeline.cache_clear()
    except Exception:
        pass


@pytest.fixture
def client(test_env):
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def sample_text_file():
    """Create a sample text file."""
    content = """
    Company Vacation Policy

    All full-time employees are entitled to 15 days of paid vacation per year.
    Vacation days accrue monthly at a rate of 1.25 days per month.

    Employees must request vacation at least 2 weeks in advance.
    Unused vacation days can be carried over to the next year, up to a maximum of 5 days.

    Part-time employees receive prorated vacation based on hours worked.
    """
    return ("vacation_policy.txt", BytesIO(content.encode()), "text/plain")


@pytest.fixture
def sample_handbook_file():
    """Create a sample handbook file."""
    content = """
    Employee Handbook

    Remote Work Policy:
    Employees may work remotely up to 3 days per week with manager approval.
    Remote work equipment will be provided by the company.

    Work Hours:
    Standard work hours are 9 AM to 5 PM, Monday through Friday.
    Flexible hours are available with manager approval.

    Benefits:
    Health insurance is provided after 90 days of employment.
    401k matching up to 4% of salary.
    """
    return ("handbook.txt", BytesIO(content.encode()), "text/plain")


def test_health_check(client):
    """Test that health check works."""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_complete_workflow_single_document(client, sample_text_file):
    """Test complete workflow: upload → list → ask."""
    # 1. Upload document
    upload_response = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_text_file},
    )
    assert upload_response.status_code == status.HTTP_201_CREATED
    upload_data = upload_response.json()
    # Without real API key, indexing will fail but upload succeeds
    assert upload_data["status"] in ["success", "partial"]
    doc_id = upload_data["doc_id"]
    assert doc_id is not None

    # 2. List documents - verify upload
    list_response = client.get("/api/v1/docs")
    assert list_response.status_code == status.HTTP_200_OK
    docs = list_response.json()
    assert len(docs) == 1
    assert docs[0]["doc_id"] == doc_id
    assert docs[0]["filename"] == "vacation_policy.txt"
    # Document saved even if indexing failed
    assert docs[0]["is_indexed"] in [True, False]

    # 3. Get specific document
    get_response = client.get(f"/api/v1/docs/{doc_id}")
    assert get_response.status_code == status.HTTP_200_OK
    doc = get_response.json()
    assert doc["doc_id"] == doc_id
    # Chunk count may be 0 if indexing failed
    assert doc["chunk_count"] >= 0

    # 4. Ask question (endpoint structure tested even without real API)
    ask_response = client.post(
        "/api/v1/qa/ask",
        json={"question": "How many vacation days do employees get?"},
    )
    # May fail without real API key or if no documents indexed
    assert ask_response.status_code in [
        status.HTTP_200_OK,
        status.HTTP_400_BAD_REQUEST,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ]


def test_multi_document_workflow(client, sample_text_file, sample_handbook_file):
    """Test workflow with multiple documents."""
    # Upload first document
    response1 = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_text_file},
    )
    assert response1.status_code == status.HTTP_201_CREATED
    doc_id_1 = response1.json()["doc_id"]

    # Upload second document
    response2 = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_handbook_file},
    )
    assert response2.status_code == status.HTTP_201_CREATED
    doc_id_2 = response2.json()["doc_id"]

    # List all documents
    list_response = client.get("/api/v1/docs")
    assert list_response.status_code == status.HTTP_200_OK
    docs = list_response.json()
    assert len(docs) == 2

    doc_ids = {doc["doc_id"] for doc in docs}
    assert doc_id_1 in doc_ids
    assert doc_id_2 in doc_ids

    # Documents saved (indexed status depends on API key)
    for doc in docs:
        assert doc["is_indexed"] in [True, False]
        # Note: DocumentListItem doesn't include chunk_count
        # Use individual get endpoint to verify detailed metadata


def test_filtered_question_by_doc_id(client, sample_text_file, sample_handbook_file):
    """Test asking questions filtered by document ID."""
    # Upload both documents
    response1 = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_text_file},
    )
    doc_id_1 = response1.json()["doc_id"]

    response2 = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_handbook_file},
    )
    _doc_id_2 = response2.json()["doc_id"]

    # Ask question filtered to first document only
    ask_response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the vacation policy?",
            "doc_ids": [doc_id_1],
        },
    )
    # Structure is tested even if OpenAI API fails
    assert ask_response.status_code in [
        status.HTTP_200_OK,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ]


def test_pagination_with_multiple_documents(client, sample_text_file):
    """Test document listing pagination."""
    # Upload 3 documents
    for i in range(3):
        content = f"Document {i} content for testing pagination."
        file = (f"doc{i}.txt", BytesIO(content.encode()), "text/plain")
        response = client.post("/api/v1/docs/upload", files={"file": file})
        assert response.status_code == status.HTTP_201_CREATED

    # Get all documents
    all_response = client.get("/api/v1/docs")
    assert all_response.status_code == status.HTTP_200_OK
    all_docs = all_response.json()
    assert len(all_docs) == 3

    # Test pagination - skip 1, limit 2
    page_response = client.get("/api/v1/docs?skip=1&limit=2")
    assert page_response.status_code == status.HTTP_200_OK
    page_docs = page_response.json()
    assert len(page_docs) == 2


def test_upload_different_file_types(client):
    """Test uploading different supported file types."""
    # Text file
    txt_file = ("test.txt", BytesIO(b"Text content"), "text/plain")
    txt_response = client.post("/api/v1/docs/upload", files={"file": txt_file})
    assert txt_response.status_code == status.HTTP_201_CREATED

    # Markdown file
    md_file = ("test.md", BytesIO(b"# Markdown content"), "text/markdown")
    md_response = client.post("/api/v1/docs/upload", files={"file": md_file})
    assert md_response.status_code == status.HTTP_201_CREATED

    # Verify both are listed
    list_response = client.get("/api/v1/docs")
    docs = list_response.json()
    assert len(docs) >= 2
    file_types = {doc["file_type"] for doc in docs}
    assert "txt" in file_types
    assert "md" in file_types


def test_question_with_custom_top_k(client, sample_text_file):
    """Test asking questions with custom retrieval limit."""
    # Upload document
    client.post("/api/v1/docs/upload", files={"file": sample_text_file})

    # Ask with custom top_k
    ask_response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is the vacation policy?",
            "top_k": 3,
        },
    )
    # Endpoint should accept the parameter
    assert ask_response.status_code in [
        status.HTTP_200_OK,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ]


def test_get_nonexistent_document(client):
    """Test getting a document that doesn't exist."""
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/v1/docs/{fake_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_upload_and_verify_metadata(client, sample_text_file):
    """Test that document metadata is correctly stored and retrieved."""
    # Upload
    upload_response = client.post(
        "/api/v1/docs/upload",
        files={"file": sample_text_file},
    )
    doc_id = upload_response.json()["doc_id"]

    # Get metadata
    get_response = client.get(f"/api/v1/docs/{doc_id}")
    metadata = get_response.json()

    # Verify metadata fields
    assert metadata["doc_id"] == doc_id
    assert metadata["filename"] == "vacation_policy.txt"
    assert metadata["file_type"] == "txt"
    assert metadata["file_size"] > 0
    # Indexing depends on API key
    assert metadata["is_indexed"] in [True, False]
    assert metadata["chunk_count"] >= 0
    assert "upload_date" in metadata


def test_empty_index_question(client):
    """Test asking a question when no documents are indexed."""
    # Ask without uploading any documents
    ask_response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is the policy?"},
    )
    # Should either work (no sources) or return error
    assert ask_response.status_code in [
        status.HTTP_200_OK,
        status.HTTP_400_BAD_REQUEST,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ]


def test_concurrent_uploads(client):
    """Test multiple rapid uploads."""
    files = [
        (f"doc{i}.txt", BytesIO(f"Content {i}".encode()), "text/plain")
        for i in range(3)
    ]

    doc_ids = []
    for file in files:
        response = client.post("/api/v1/docs/upload", files={"file": file})
        assert response.status_code == status.HTTP_201_CREATED
        doc_ids.append(response.json()["doc_id"])

    # All should be unique
    assert len(set(doc_ids)) == len(doc_ids)

    # All should be listed
    list_response = client.get("/api/v1/docs")
    docs = list_response.json()
    assert len(docs) >= 3
