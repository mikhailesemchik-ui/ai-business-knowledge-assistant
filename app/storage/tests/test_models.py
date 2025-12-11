"""Tests for Pydantic data models."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.storage.models import (
    AnswerResponse,
    DocumentChunk,
    DocumentListItem,
    DocumentMetadata,
    DocumentType,
    DocumentUploadResponse,
    QuestionRequest,
    SourceReference,
)


def test_document_type_enum():
    """Test DocumentType enum values."""
    assert DocumentType.PDF == "pdf"
    assert DocumentType.DOCX == "docx"
    assert DocumentType.TXT == "txt"
    assert DocumentType.MARKDOWN == "md"


def test_document_metadata_creation():
    """Test DocumentMetadata model creation with valid data."""
    doc_id = uuid4()
    now = datetime.now(UTC)

    metadata = DocumentMetadata(
        doc_id=doc_id,
        filename="test.pdf",
        original_filename="test.pdf",
        file_type="pdf",
        file_size=1024,
        upload_date=now,
    )

    assert metadata.doc_id == doc_id
    assert metadata.filename == "test.pdf"
    assert metadata.file_type == "pdf"
    assert metadata.file_size == 1024
    assert metadata.chunk_count == 0
    assert metadata.is_indexed is False


def test_document_metadata_default_values():
    """Test DocumentMetadata default field values."""
    metadata = DocumentMetadata(
        filename="test.pdf",
        original_filename="test.pdf",
        file_type="pdf",
        file_size=1024,
    )

    assert isinstance(metadata.doc_id, UUID)
    assert isinstance(metadata.upload_date, datetime)
    assert isinstance(metadata.created_at, datetime)
    assert isinstance(metadata.updated_at, datetime)
    assert metadata.chunk_count == 0
    assert metadata.is_indexed is False


def test_document_metadata_validation_filename():
    """Test filename validation (min_length)."""
    with pytest.raises(ValidationError):
        DocumentMetadata(
            filename="",  # Empty filename should fail
            original_filename="test.pdf",
            file_type="pdf",
            file_size=1024,
        )


def test_document_metadata_validation_file_size():
    """Test file_size validation (must be > 0)."""
    with pytest.raises(ValidationError):
        DocumentMetadata(
            filename="test.pdf",
            original_filename="test.pdf",
            file_type="pdf",
            file_size=0,  # Zero size should fail
        )


def test_document_upload_response():
    """Test DocumentUploadResponse model."""
    doc_id = uuid4()

    response = DocumentUploadResponse(
        doc_id=doc_id,
        filename="test.pdf",
        status="success",
        message="Document uploaded successfully",
    )

    assert response.doc_id == doc_id
    assert response.filename == "test.pdf"
    assert response.status == "success"


def test_document_list_item():
    """Test DocumentListItem model."""
    doc_id = uuid4()
    now = datetime.now(UTC)

    item = DocumentListItem(
        doc_id=doc_id,
        filename="test.pdf",
        file_type="pdf",
        file_size=1024,
        upload_date=now,
        is_indexed=True,
    )

    assert item.doc_id == doc_id
    assert item.is_indexed is True


def test_question_request_valid():
    """Test QuestionRequest with valid data."""
    request = QuestionRequest(question="What is the policy?")

    assert request.question == "What is the policy?"
    assert request.doc_ids is None
    assert request.top_k is None


def test_question_request_with_doc_ids():
    """Test QuestionRequest with doc_ids filter."""
    doc_id1 = uuid4()
    doc_id2 = uuid4()

    request = QuestionRequest(
        question="What is the policy?",
        doc_ids=[doc_id1, doc_id2],
        top_k=3,
    )

    assert len(request.doc_ids) == 2
    assert request.top_k == 3


def test_question_request_validation_empty_question():
    """Test that empty question is rejected."""
    with pytest.raises(ValidationError):
        QuestionRequest(question="")


def test_question_request_validation_question_too_long():
    """Test that questions over 1000 chars are rejected."""
    long_question = "a" * 1001

    with pytest.raises(ValidationError):
        QuestionRequest(question=long_question)


def test_question_request_validation_top_k_range():
    """Test top_k validation (> 0 and <= 20)."""
    # Valid top_k
    request = QuestionRequest(question="Test?", top_k=5)
    assert request.top_k == 5

    # Invalid: zero
    with pytest.raises(ValidationError):
        QuestionRequest(question="Test?", top_k=0)

    # Invalid: too large
    with pytest.raises(ValidationError):
        QuestionRequest(question="Test?", top_k=21)


def test_source_reference():
    """Test SourceReference model."""
    doc_id = uuid4()

    source = SourceReference(
        doc_id=doc_id,
        doc_name="policy.pdf",
        chunk_text="This is a relevant chunk of text.",
        page_number=5,
        relevance_score=0.92,
    )

    assert source.doc_id == doc_id
    assert source.page_number == 5
    assert source.relevance_score == 0.92


def test_source_reference_validation_score_range():
    """Test relevance_score validation (0.0 to 1.0)."""
    doc_id = uuid4()

    # Valid score
    source = SourceReference(
        doc_id=doc_id,
        doc_name="test.pdf",
        chunk_text="text",
        relevance_score=0.5,
    )
    assert source.relevance_score == 0.5

    # Invalid: negative
    with pytest.raises(ValidationError):
        SourceReference(
            doc_id=doc_id,
            doc_name="test.pdf",
            chunk_text="text",
            relevance_score=-0.1,
        )

    # Invalid: > 1.0
    with pytest.raises(ValidationError):
        SourceReference(
            doc_id=doc_id,
            doc_name="test.pdf",
            chunk_text="text",
            relevance_score=1.1,
        )


def test_answer_response():
    """Test AnswerResponse model."""
    doc_id = uuid4()

    source = SourceReference(
        doc_id=doc_id,
        doc_name="policy.pdf",
        chunk_text="Relevant text",
        relevance_score=0.9,
    )

    response = AnswerResponse(
        answer="The policy states...",
        sources=[source],
        processing_time=2.34,
    )

    assert response.answer == "The policy states..."
    assert len(response.sources) == 1
    assert response.processing_time == 2.34


def test_answer_response_empty_sources():
    """Test AnswerResponse with no sources."""
    response = AnswerResponse(
        answer="I don't have enough information.", sources=[]
    )

    assert len(response.sources) == 0


def test_document_chunk():
    """Test DocumentChunk model."""
    doc_id = uuid4()

    chunk = DocumentChunk(
        doc_id=doc_id,
        content="This is a chunk of text from the document.",
        chunk_index=0,
        page_number=1,
        metadata={"file_type": "pdf"},
    )

    assert chunk.doc_id == doc_id
    assert chunk.content == "This is a chunk of text from the document."
    assert chunk.chunk_index == 0
    assert chunk.page_number == 1
    assert isinstance(chunk.chunk_id, UUID)


def test_document_chunk_default_metadata():
    """Test DocumentChunk with default metadata."""
    doc_id = uuid4()

    chunk = DocumentChunk(
        doc_id=doc_id, content="Test content", chunk_index=0
    )

    assert chunk.metadata == {}
    assert chunk.page_number is None


def test_document_chunk_validation_content():
    """Test DocumentChunk content validation (min_length)."""
    doc_id = uuid4()

    with pytest.raises(ValidationError):
        DocumentChunk(
            doc_id=doc_id,
            content="",  # Empty content should fail
            chunk_index=0,
        )


def test_document_chunk_validation_index():
    """Test DocumentChunk index validation (>= 0)."""
    doc_id = uuid4()

    with pytest.raises(ValidationError):
        DocumentChunk(
            doc_id=doc_id,
            content="Test content",
            chunk_index=-1,  # Negative index should fail
        )
