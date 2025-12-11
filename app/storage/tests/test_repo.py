"""Tests for document repository."""

import tempfile
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest

from app.storage.models import DocumentMetadata
from app.storage.repo import DocumentRepository


@pytest.fixture
async def repo():
    """Create temporary database and repository."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        repository = DocumentRepository(str(db_path))
        await repository.initialize()
        yield repository


@pytest.fixture
def sample_metadata():
    """Create sample document metadata."""
    return DocumentMetadata(
        filename="test.pdf",
        original_filename="test.pdf",
        file_type="pdf",
        file_size=1024,
    )


@pytest.mark.asyncio
async def test_initialize_creates_schema(repo):
    """Test that initialize creates database schema."""
    # Should not raise any errors
    await repo.initialize()
    assert Path(repo.db_path).exists()


@pytest.mark.asyncio
async def test_create_document(repo, sample_metadata):
    """Test creating document metadata."""
    result = await repo.create(sample_metadata)

    assert result.doc_id == sample_metadata.doc_id
    assert result.filename == "test.pdf"
    assert result.file_type == "pdf"


@pytest.mark.asyncio
async def test_get_by_id_existing(repo, sample_metadata):
    """Test retrieving existing document by ID."""
    await repo.create(sample_metadata)

    retrieved = await repo.get_by_id(sample_metadata.doc_id)

    assert retrieved is not None
    assert retrieved.doc_id == sample_metadata.doc_id
    assert retrieved.filename == sample_metadata.filename


@pytest.mark.asyncio
async def test_get_by_id_not_found(repo):
    """Test retrieving non-existent document returns None."""
    non_existent_id = uuid4()

    result = await repo.get_by_id(non_existent_id)

    assert result is None


@pytest.mark.asyncio
async def test_list_all_empty(repo):
    """Test listing documents when none exist."""
    documents = await repo.list_all()

    assert len(documents) == 0


@pytest.mark.asyncio
async def test_list_all_with_documents(repo):
    """Test listing multiple documents."""
    # Create 3 documents
    for i in range(3):
        metadata = DocumentMetadata(
            filename=f"test{i}.pdf",
            original_filename=f"test{i}.pdf",
            file_type="pdf",
            file_size=1024 * (i + 1),
        )
        await repo.create(metadata)

    documents = await repo.list_all()

    assert len(documents) == 3


@pytest.mark.asyncio
async def test_list_all_pagination(repo):
    """Test pagination in list_all."""
    # Create 5 documents
    for i in range(5):
        metadata = DocumentMetadata(
            filename=f"test{i}.pdf",
            original_filename=f"test{i}.pdf",
            file_type="pdf",
            file_size=1024,
        )
        await repo.create(metadata)

    # Get first 2
    page1 = await repo.list_all(skip=0, limit=2)
    assert len(page1) == 2

    # Get next 2
    page2 = await repo.list_all(skip=2, limit=2)
    assert len(page2) == 2

    # Verify different documents
    assert page1[0].doc_id != page2[0].doc_id


@pytest.mark.asyncio
async def test_update_index_status(repo, sample_metadata):
    """Test updating document index status."""
    await repo.create(sample_metadata)

    # Update index status
    await repo.update_index_status(
        sample_metadata.doc_id, is_indexed=True, chunk_count=42
    )

    # Retrieve and verify
    updated = await repo.get_by_id(sample_metadata.doc_id)
    assert updated.is_indexed is True
    assert updated.chunk_count == 42


@pytest.mark.asyncio
async def test_delete_existing(repo, sample_metadata):
    """Test deleting existing document."""
    await repo.create(sample_metadata)

    result = await repo.delete(sample_metadata.doc_id)

    assert result is True

    # Verify deleted
    retrieved = await repo.get_by_id(sample_metadata.doc_id)
    assert retrieved is None


@pytest.mark.asyncio
async def test_delete_non_existent(repo):
    """Test deleting non-existent document returns False."""
    non_existent_id = uuid4()

    result = await repo.delete(non_existent_id)

    assert result is False


@pytest.mark.asyncio
async def test_exists_true(repo, sample_metadata):
    """Test exists returns True for existing document."""
    await repo.create(sample_metadata)

    result = await repo.exists(sample_metadata.doc_id)

    assert result is True


@pytest.mark.asyncio
async def test_exists_false(repo):
    """Test exists returns False for non-existent document."""
    non_existent_id = uuid4()

    result = await repo.exists(non_existent_id)

    assert result is False


@pytest.mark.asyncio
async def test_list_ordered_by_upload_date(repo):
    """Test that list_all returns documents ordered by upload date desc."""
    # Create documents with different timestamps
    doc1 = DocumentMetadata(
        filename="old.pdf",
        original_filename="old.pdf",
        file_type="pdf",
        file_size=1024,
        upload_date=datetime(2023, 1, 1, tzinfo=UTC),
    )
    doc2 = DocumentMetadata(
        filename="new.pdf",
        original_filename="new.pdf",
        file_type="pdf",
        file_size=1024,
        upload_date=datetime(2024, 1, 1, tzinfo=UTC),
    )

    await repo.create(doc1)
    await repo.create(doc2)

    documents = await repo.list_all()

    # Most recent should be first
    assert documents[0].filename == "new.pdf"
    assert documents[1].filename == "old.pdf"
