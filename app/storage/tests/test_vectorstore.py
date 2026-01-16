"""Tests for vector store manager."""

import tempfile
from unittest.mock import MagicMock, patch

import pytest

from app.storage.vectorstore import VectorStoreManager


@pytest.fixture
def mock_embeddings():
    """Create mock OpenAI embeddings."""
    with patch("app.storage.vectorstore.OpenAIEmbeddings") as mock_class:
        mock_instance = MagicMock()
        # Return deterministic embeddings for testing
        mock_instance.embed_documents.side_effect = lambda texts: [
            [0.1, 0.2, 0.3] for _ in texts
        ]
        mock_instance.embed_query.return_value = [0.1, 0.2, 0.3]
        mock_class.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def vector_store(mock_embeddings):
    """Create temporary vector store."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(
            persist_directory=tmpdir, collection_name="test_docs"
        )
        store.initialize()
        yield store
        # Properly close connections for Windows
        if store.client:
            store.client.clear_system_cache()
        store.client = None
        store.collection = None


def test_initialize_creates_collection(mock_embeddings):
    """Test that initialize creates collection."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir, "test_docs")
        store.initialize()

        assert store.client is not None
        assert store.collection is not None
        assert store.collection.name == "test_docs"

        # Clean up for Windows
        if store.client:
            store.client.clear_system_cache()
        store.client = None
        store.collection = None


def test_add_documents_success(vector_store, mock_embeddings):
    """Test adding documents to vector store."""
    texts = ["This is document 1", "This is document 2"]
    metadatas = [
        {"doc_id": "id1", "doc_name": "doc1.pdf"},
        {"doc_id": "id2", "doc_name": "doc2.pdf"},
    ]

    ids = vector_store.add_documents(texts, metadatas)

    assert len(ids) == 2
    assert vector_store.get_collection_size() == 2


def test_add_documents_mismatched_lengths(vector_store, mock_embeddings):
    """Test that mismatched texts/metadatas raises error."""
    texts = ["Document 1", "Document 2"]
    metadatas = [{"doc_id": "id1"}]  # Only one metadata

    with pytest.raises(ValueError, match="same length"):
        vector_store.add_documents(texts, metadatas)


def test_add_documents_not_initialized(mock_embeddings):
    """Test that add_documents fails if not initialized."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir)
        # Don't call initialize()

        with pytest.raises(ValueError, match="not initialized"):
            store.add_documents(["text"], [{"doc_id": "1"}])


def test_similarity_search(vector_store, mock_embeddings):
    """Test similarity search."""
    # Add documents
    texts = ["Python programming", "JavaScript programming"]
    metadatas = [
        {"doc_id": "id1", "doc_name": "python.pdf"},
        {"doc_id": "id2", "doc_name": "javascript.pdf"},
    ]
    vector_store.add_documents(texts, metadatas)

    # Search
    results = vector_store.similarity_search("Python", k=2)

    assert len(results) <= 2
    assert all("document" in r for r in results)
    assert all("metadata" in r for r in results)
    assert all("distance" in r for r in results)


def test_similarity_search_with_filter(vector_store, mock_embeddings):
    """Test similarity search with metadata filter."""
    # Add documents
    texts = ["Document about Python", "Document about JavaScript"]
    metadatas = [
        {"doc_id": "id1", "doc_name": "python.pdf"},
        {"doc_id": "id2", "doc_name": "javascript.pdf"},
    ]
    vector_store.add_documents(texts, metadatas)

    # Search with filter
    results = vector_store.similarity_search(
        "programming", k=5, filter_dict={"doc_id": "id1"}
    )

    # Should only return results matching filter
    for result in results:
        assert result["metadata"]["doc_id"] == "id1"


def test_similarity_search_empty_collection(vector_store, mock_embeddings):
    """Test similarity search on empty collection."""
    results = vector_store.similarity_search("test query", k=5)

    assert len(results) == 0


def test_similarity_search_not_initialized(mock_embeddings):
    """Test that similarity_search fails if not initialized."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir)

        with pytest.raises(ValueError, match="not initialized"):
            store.similarity_search("query")


def test_delete_by_doc_id(vector_store, mock_embeddings):
    """Test deleting chunks by doc_id."""
    # Add documents
    texts = ["Doc1 chunk1", "Doc1 chunk2", "Doc2 chunk1"]
    metadatas = [
        {"doc_id": "id1"},
        {"doc_id": "id1"},
        {"doc_id": "id2"},
    ]
    vector_store.add_documents(texts, metadatas)

    initial_size = vector_store.get_collection_size()
    assert initial_size == 3

    # Delete all chunks for doc_id "id1"
    vector_store.delete_by_doc_id("id1")

    # Should have 1 document left
    remaining = vector_store.get_collection_size()
    assert remaining == 1


def test_delete_by_doc_id_not_initialized(mock_embeddings):
    """Test that delete_by_doc_id fails if not initialized."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir)

        with pytest.raises(ValueError, match="not initialized"):
            store.delete_by_doc_id("id1")


def test_get_collection_size(vector_store, mock_embeddings):
    """Test getting collection size."""
    assert vector_store.get_collection_size() == 0

    # Add documents
    texts = ["Doc1", "Doc2", "Doc3"]
    metadatas = [{"doc_id": f"id{i}"} for i in range(3)]
    vector_store.add_documents(texts, metadatas)

    assert vector_store.get_collection_size() == 3


def test_get_collection_size_not_initialized(mock_embeddings):
    """Test that get_collection_size fails if not initialized."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir)

        with pytest.raises(ValueError, match="not initialized"):
            store.get_collection_size()


def test_reset_collection(vector_store, mock_embeddings):
    """Test resetting (deleting all documents from) collection."""
    # Add documents
    texts = ["Doc1", "Doc2"]
    metadatas = [{"doc_id": "id1"}, {"doc_id": "id2"}]
    vector_store.add_documents(texts, metadatas)

    assert vector_store.get_collection_size() == 2

    # Reset collection
    vector_store.reset_collection()

    assert vector_store.get_collection_size() == 0


def test_reset_collection_not_initialized(mock_embeddings):
    """Test that reset_collection fails if not initialized."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        store = VectorStoreManager(tmpdir)

        with pytest.raises(ValueError, match="not initialized"):
            store.reset_collection()
