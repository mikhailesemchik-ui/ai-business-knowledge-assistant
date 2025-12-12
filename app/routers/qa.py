"""Question answering API endpoints."""

import logging
import time
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.rag import RAGPipeline
from app.deps import get_rag_pipeline
from app.storage.models import AnswerResponse, QuestionRequest

router = APIRouter(prefix="/qa")
logger = logging.getLogger(__name__)


@router.post(
    "/ask",
    response_model=AnswerResponse,
    summary="Ask a question",
    description="Ask a question and get an answer based on indexed documents",
)
async def ask_question(
    request: QuestionRequest,
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """
    Ask a question and get an AI-generated answer based on document content.

    The answer is generated using RAG (Retrieval Augmented Generation):
    1. Retrieves relevant document chunks from vector store
    2. Uses LLM to generate answer based on retrieved context
    3. Returns answer with source citations

    Args:
        request: Question request with optional filters
        rag: RAG pipeline dependency

    Returns:
        AnswerResponse with answer, sources, and processing time

    Raises:
        HTTPException: If question is invalid or processing fails
    """
    # Validate question
    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty",
        )

    # Start timing
    start_time = time.time()

    try:
        # Process question through RAG pipeline
        logger.info(
            f"Processing question: '{request.question[:100]}...' "
            f"(doc_ids={request.doc_ids}, top_k={request.top_k})"
        )

        response = await rag.ask(
            question=request.question,
            doc_ids=request.doc_ids,
            top_k=request.top_k or 5,
            temperature=request.temperature or 0.0,
        )

        processing_time = time.time() - start_time
        logger.info(
            f"Question answered in {processing_time:.2f}s, "
            f"{len(response.sources)} sources"
        )

        # Update processing time
        response.processing_time = processing_time

        return response

    except ValueError as e:
        # Handle validation errors from RAG pipeline
        logger.warning(f"Invalid request: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Error processing question: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process question: {str(e)}",
        )
