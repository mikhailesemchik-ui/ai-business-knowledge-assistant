"""Tests for RAG pipeline."""

import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.core.llm import LLMClient
from app.core.rag import RAGPipeline
from app.storage.vectorstore import VectorStoreManager


@pytest.fixture
def mock_vector_store():
    """Create mock vector store."""
    mock = MagicMock(spec=VectorStoreManager)
    mock.add_documents.return_value = ["id1", "id2"]
    mock.similarity_search.return_value = [
        {
            "document": "This is relevant content",
            "metadata": {
                "doc_id": str(uuid4()),
                "doc_name": "test.pdf",
                "page_number": 1,
            },
            "distance": 0.1,
        }
    ]
    return mock


@pytest.fixture
def mock_llm_client():
    """Create mock LLM client."""
    mock = MagicMock(spec=LLMClient)
    mock.agenerate = AsyncMock(return_value="This is the answer")
    return mock


@pytest.fixture
def rag_pipeline(mock_vector_store, mock_llm_client):
    """Create RAG pipeline with mocks."""
    return RAGPipeline(
        vector_store=mock_vector_store,
        llm_client=mock_llm_client,
        chunk_size=100,
        chunk_overlap=20,
    )


def test_chunk_text(rag_pipeline):
    """Test text chunking."""
    text = "This is a test document. " * 50  # Long text
    doc_metadata = {
        "doc_id": uuid4(),
        "doc_name": "test.pdf",
        "file_type": "pdf",
    }

    chunks = rag_pipeline.chunk_text(text, doc_metadata)

    assert len(chunks) > 0
    assert all(chunk.content for chunk in chunks)
    assert all(chunk.doc_id == doc_metadata["doc_id"] for chunk in chunks)


def test_chunk_text_preserves_metadata(rag_pipeline):
    """Test that chunking preserves document metadata."""
    doc_id = uuid4()
    text = "Test content " * 20
    doc_metadata = {
        "doc_id": doc_id,
        "doc_name": "document.pdf",
        "file_type": "pdf",
    }

    chunks = rag_pipeline.chunk_text(text, doc_metadata)

    for chunk in chunks:
        assert chunk.doc_id == doc_id
        assert chunk.metadata["doc_name"] == "document.pdf"
        assert chunk.metadata["file_type"] == "pdf"


@pytest.mark.asyncio
async def test_index_document_success(rag_pipeline, mock_vector_store):
    """Test successful document indexing."""
    doc_id = uuid4()

    # Create temporary text file
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write("This is test content for indexing. " * 10)
        temp_path = Path(f.name)

    try:
        chunk_count = await rag_pipeline.index_document(
            doc_id=doc_id,
            file_path=temp_path,
            file_type="txt",
            filename="test.txt",
        )

        assert chunk_count > 0
        mock_vector_store.add_documents.assert_called_once()
    finally:
        temp_path.unlink()


@pytest.mark.asyncio
async def test_ask_with_results(rag_pipeline, mock_llm_client):
    """Test asking question with results found."""
    question = "What is the policy?"

    response = await rag_pipeline.ask(question, top_k=3)

    assert response.answer == "This is the answer"
    assert len(response.sources) > 0
    assert response.processing_time >= 0
    mock_llm_client.agenerate.assert_called_once()


@pytest.mark.asyncio
async def test_ask_no_results(rag_pipeline, mock_vector_store):
    """Test asking question with no results."""
    mock_vector_store.similarity_search.return_value = []

    response = await rag_pipeline.ask("Unanswerable question")

    assert "don't have enough information" in response.answer
    assert len(response.sources) == 0


@pytest.mark.asyncio
async def test_ask_with_doc_ids_filter(rag_pipeline, mock_vector_store):
    """Test asking question with doc_ids filter."""
    doc_id = uuid4()

    await rag_pipeline.ask("Question", doc_ids=[doc_id], top_k=5)

    # Verify filter was passed to similarity search
    call_args = mock_vector_store.similarity_search.call_args
    assert call_args.kwargs["filter_dict"] is not None


@pytest.mark.asyncio
async def test_ask_with_multiple_doc_ids(rag_pipeline, mock_vector_store):
    """Test asking with multiple document IDs."""
    doc_ids = [uuid4(), uuid4()]

    await rag_pipeline.ask("Question", doc_ids=doc_ids)

    # Verify filter uses $in for multiple IDs
    call_args = mock_vector_store.similarity_search.call_args
    filter_dict = call_args.kwargs["filter_dict"]
    assert "$in" in filter_dict["doc_id"]


def test_build_prompt_includes_context(rag_pipeline):
    """Test that prompt building includes context."""
    question = "What is the policy?"
    contexts = [
        {
            "document": "The policy states X",
            "metadata": {"doc_name": "policy.pdf"},
            "distance": 0.1,
        }
    ]

    prompt = rag_pipeline._build_prompt(question, contexts)

    assert question in prompt
    assert "The policy states X" in prompt
    assert "policy.pdf" in prompt


def test_build_prompt_has_instructions(rag_pipeline):
    """Test that prompt has proper instructions."""
    contexts = [
        {
            "document": "Content",
            "metadata": {"doc_name": "test.pdf"},
            "distance": 0.1,
        }
    ]

    prompt = rag_pipeline._build_prompt("Question?", contexts)

    assert "ONLY" in prompt or "only" in prompt.lower()
    assert "context" in prompt.lower()


def test_format_sources(rag_pipeline):
    """Test formatting retrieved chunks to source references."""
    doc_id = uuid4()
    chunks = [
        {
            "document": "This is the content " * 50,  # Long content
            "metadata": {
                "doc_id": str(doc_id),
                "doc_name": "test.pdf",
                "page_number": 1,
            },
            "distance": 0.15,
        }
    ]

    sources = rag_pipeline._format_sources(chunks)

    assert len(sources) == 1
    assert sources[0].doc_id == doc_id
    assert sources[0].doc_name == "test.pdf"
    assert len(sources[0].chunk_text) <= 500  # Should be truncated
    assert 0.0 <= sources[0].relevance_score <= 1.0


def test_format_sources_converts_distance_to_score(rag_pipeline):
    """Test that distance is converted to relevance score."""
    doc_id_1 = str(uuid4())
    doc_id_2 = str(uuid4())
    chunks = [
        {
            "document": "Content",
            "metadata": {
                "doc_id": doc_id_1,
                "doc_name": "test.pdf",
            },
            "distance": 0.0,  # Perfect match
        },
        {
            "document": "Content",
            "metadata": {
                "doc_id": doc_id_2,
                "doc_name": "test2.pdf",
            },
            "distance": 1.0,  # Poor match
        },
    ]

    sources = rag_pipeline._format_sources(chunks)

    # Results are sorted by relevance (highest first)
    # Lower distance = higher score, so test.pdf should be first
    assert sources[0].doc_name == "test.pdf"
    assert sources[0].relevance_score > sources[1].relevance_score


def test_format_sources_deduplicates_by_doc_id(rag_pipeline):
    """Test that multiple chunks from same document are deduplicated."""
    doc_id = str(uuid4())
    chunks = [
        {
            "document": "First chunk content",
            "metadata": {
                "doc_id": doc_id,
                "doc_name": "report.pdf",
                "page_number": 1,
            },
            "distance": 0.3,
        },
        {
            "document": "Second chunk content",
            "metadata": {
                "doc_id": doc_id,
                "doc_name": "report.pdf",
                "page_number": 2,
            },
            "distance": 0.1,  # Better match
        },
        {
            "document": "Third chunk content",
            "metadata": {
                "doc_id": doc_id,
                "doc_name": "report.pdf",
                "page_number": 3,
            },
            "distance": 0.5,
        },
    ]

    sources = rag_pipeline._format_sources(chunks)

    # Should only return one source for this document
    assert len(sources) == 1
    assert sources[0].doc_name == "report.pdf"
    # Should keep the chunk with best relevance (lowest distance = 0.1)
    assert sources[0].chunk_text == "Second chunk content"
    assert sources[0].relevance_score == pytest.approx(0.9)


def test_format_sources_keeps_best_from_each_document(rag_pipeline):
    """Test deduplication keeps highest relevance source per document."""
    doc_id_1 = str(uuid4())
    doc_id_2 = str(uuid4())
    chunks = [
        {
            "document": "Doc1 chunk A",
            "metadata": {"doc_id": doc_id_1, "doc_name": "doc1.pdf"},
            "distance": 0.4,
        },
        {
            "document": "Doc2 chunk A",
            "metadata": {"doc_id": doc_id_2, "doc_name": "doc2.pdf"},
            "distance": 0.2,
        },
        {
            "document": "Doc1 chunk B (better)",
            "metadata": {"doc_id": doc_id_1, "doc_name": "doc1.pdf"},
            "distance": 0.1,  # Best for doc1
        },
        {
            "document": "Doc2 chunk B",
            "metadata": {"doc_id": doc_id_2, "doc_name": "doc2.pdf"},
            "distance": 0.3,
        },
    ]

    sources = rag_pipeline._format_sources(chunks)

    # Should return 2 sources (one per document)
    assert len(sources) == 2

    # Sources should be sorted by relevance (highest first)
    # doc1 best: 0.1 distance = 0.9 score
    # doc2 best: 0.2 distance = 0.8 score
    assert sources[0].doc_name == "doc1.pdf"
    assert sources[0].chunk_text == "Doc1 chunk B (better)"
    assert sources[1].doc_name == "doc2.pdf"
    assert sources[1].chunk_text == "Doc2 chunk A"


@pytest.mark.asyncio
async def test_delete_document_success(rag_pipeline, mock_vector_store):
    """Test successful document deletion from vector store."""
    doc_id = uuid4()

    result = await rag_pipeline.delete_document(doc_id)

    assert result is True
    mock_vector_store.delete_by_doc_id.assert_called_once_with(str(doc_id))


@pytest.mark.asyncio
async def test_delete_document_calls_vector_store(rag_pipeline, mock_vector_store):
    """Test that delete_document passes correct doc_id to vector store."""
    doc_id = uuid4()

    await rag_pipeline.delete_document(doc_id)

    # Verify the doc_id is converted to string
    call_args = mock_vector_store.delete_by_doc_id.call_args
    assert call_args[0][0] == str(doc_id)


@pytest.mark.asyncio
async def test_delete_document_propagates_errors(rag_pipeline, mock_vector_store):
    """Test that errors from vector store are propagated."""
    mock_vector_store.delete_by_doc_id.side_effect = ValueError(
        "Collection not initialized"
    )
    doc_id = uuid4()

    with pytest.raises(ValueError, match="Collection not initialized"):
        await rag_pipeline.delete_document(doc_id)
