"""Document management API endpoints."""

import logging
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.config import get_settings
from app.core.rag import RAGPipeline
from app.deps import get_document_repository, get_rag_pipeline
from app.storage.models import (
    DocumentListItem,
    DocumentMetadata,
    DocumentUploadResponse,
)
from app.storage.repo import DocumentRepository

router = APIRouter(prefix="/docs")
logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a document",
    description="Upload PDF, DOCX, TXT, or Markdown document for indexing",
)
async def upload_document(
    file: UploadFile = File(...),
    repo: DocumentRepository = Depends(get_document_repository),
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """Upload and index a document."""
    # Validate file extension
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(SUPPORTED_EXTENSIONS)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Supported: {supported}",
        )

    # Generate UUID and prepare file path
    doc_id = uuid4()
    settings = get_settings()
    file_path = settings.docs_dir / f"{doc_id}{file_ext}"

    try:
        # Save uploaded file
        content = await file.read()
        file_path.write_bytes(content)

        file_size = len(content)

        # Create metadata record
        metadata = DocumentMetadata(
            doc_id=doc_id,
            filename=file.filename,
            original_filename=file.filename,
            file_type=file_ext.lstrip("."),
            file_size=file_size,
            upload_date=datetime.now(UTC),
            chunk_count=0,
            is_indexed=False,
        )

        await repo.create(metadata)
        logger.info(f"Document metadata created: {doc_id}")

        # Index document
        try:
            chunk_count = await rag.index_document(
                doc_id=doc_id,
                file_path=file_path,
                file_type=file_ext.lstrip("."),
                filename=file.filename,
            )

            # Update metadata with index status
            await repo.update_index_status(
                doc_id=doc_id, is_indexed=True, chunk_count=chunk_count
            )

            logger.info(
                f"Document indexed successfully: {doc_id} "
                f"({chunk_count} chunks)"
            )

            return DocumentUploadResponse(
                doc_id=doc_id,
                filename=file.filename,
                status="success",
                message=f"Document uploaded and indexed ({chunk_count} chunks)",
            )

        except Exception as e:
            # Index failed but file saved
            logger.error(f"Indexing failed for {doc_id}: {e}", exc_info=True)
            return DocumentUploadResponse(
                doc_id=doc_id,
                filename=file.filename,
                status="partial",
                message=f"Document uploaded but indexing failed: {str(e)}",
            )

    except Exception as e:
        # Clean up file if save failed
        if file_path.exists():
            file_path.unlink()
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload document: {str(e)}",
        )


@router.get(
    "",
    response_model=list[DocumentListItem],
    summary="List documents",
    description="Get list of all uploaded documents with pagination",
)
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    repo: DocumentRepository = Depends(get_document_repository),
):
    """List all documents with pagination."""
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="skip must be >= 0",
        )

    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="limit must be between 1 and 1000",
        )

    documents = await repo.list_all(skip=skip, limit=limit)

    return [
        DocumentListItem(
            doc_id=doc.doc_id,
            filename=doc.filename,
            file_type=doc.file_type,
            file_size=doc.file_size,
            upload_date=doc.upload_date,
            is_indexed=doc.is_indexed,
        )
        for doc in documents
    ]


@router.get(
    "/{doc_id}",
    response_model=DocumentMetadata,
    summary="Get document details",
    description="Retrieve metadata for a specific document by ID",
)
async def get_document(
    doc_id: str,
    repo: DocumentRepository = Depends(get_document_repository),
):
    """Get document metadata by ID."""
    try:
        from uuid import UUID

        doc_uuid = UUID(doc_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document ID format",
        )

    document = await repo.get_by_id(doc_uuid)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found",
        )

    return document


@router.post(
    "/{doc_id}/reindex",
    response_model=DocumentUploadResponse,
    summary="Re-index a document",
    description="Re-index an existing document that failed to index or needs updating",
)
async def reindex_document(
    doc_id: str,
    repo: DocumentRepository = Depends(get_document_repository),
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """Re-index an existing document."""
    try:
        from uuid import UUID

        doc_uuid = UUID(doc_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document ID format",
        )

    # Get document metadata
    document = await repo.get_by_id(doc_uuid)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found",
        )

    settings = get_settings()
    # File is stored as {uuid}.{ext}, not original filename
    file_ext = f".{document.file_type}"
    file_path = settings.docs_dir / f"{doc_uuid}{file_ext}"

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document file not found: {document.filename}",
        )

    try:
        # Delete existing chunks from vector store
        try:
            await rag.delete_document(doc_uuid)
            logger.info(f"Deleted old chunks for {doc_id}")
        except Exception as e:
            logger.warning(f"No existing chunks to delete: {e}")

        # Re-index document
        chunk_count = await rag.index_document(
            doc_id=doc_uuid,
            file_path=file_path,
            file_type=document.file_type,
            filename=document.filename,
        )

        # Update metadata with new index status
        await repo.update_index_status(
            doc_id=doc_uuid, is_indexed=True, chunk_count=chunk_count
        )

        logger.info(
            f"Document re-indexed successfully: {doc_id} ({chunk_count} chunks)"
        )

        return DocumentUploadResponse(
            doc_id=doc_uuid,
            filename=document.filename,
            status="success",
            message=f"Document re-indexed successfully ({chunk_count} chunks)",
        )

    except Exception as e:
        logger.error(f"Re-indexing failed for {doc_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to re-index document: {str(e)}",
        )


@router.delete(
    "/{doc_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete document",
    description="Delete a document and remove it from the index",
)
async def delete_document(
    doc_id: str,
    repo: DocumentRepository = Depends(get_document_repository),
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """Delete document and remove from index."""
    try:
        from uuid import UUID

        doc_uuid = UUID(doc_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document ID format",
        )

    # Get document metadata
    document = await repo.get_by_id(doc_uuid)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found",
        )

    try:
        # Delete from vector store
        await rag.delete_document(doc_uuid)
        logger.info(f"Deleted document from vector store: {doc_id}")
    except Exception as e:
        logger.warning(f"Failed to delete from vector store: {e}")

    try:
        # Delete physical file
        settings = get_settings()
        # File is stored as {uuid}.{ext}, not original filename
        file_ext = f".{document.file_type}"
        file_path = settings.docs_dir / f"{doc_uuid}{file_ext}"
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to delete file: {e}")

    # Delete from database
    await repo.delete(doc_uuid)
    logger.info(f"Deleted document from database: {doc_id}")

    return None
