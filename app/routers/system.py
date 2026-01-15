"""System management API endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.auth import verify_api_key
from app.core.rag import RAGPipeline
from app.deps import get_rag_pipeline

router = APIRouter(prefix="/system")
logger = logging.getLogger(__name__)


@router.get(
    "/stats",
    summary="Get system statistics",
    description="Get system-wide statistics including vector store info",
)
async def get_system_stats(
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """Get system statistics."""
    try:
        total_chunks = rag.vector_store.get_collection_size()

        return {
            "total_chunks": total_chunks,
            "status": "healthy",
        }
    except Exception as e:
        logger.error(f"Failed to get system stats: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get system stats: {str(e)}",
        )


@router.post(
    "/reset-vector-store",
    summary="Reset vector store",
    description="Clear all chunks from the vector store (documents remain uploaded)",
    dependencies=[Depends(verify_api_key)],
)
async def reset_vector_store(
    rag: RAGPipeline = Depends(get_rag_pipeline),
):
    """Reset the vector store, removing all indexed chunks."""
    try:
        # Reset the collection
        rag.vector_store.reset_collection()

        logger.info("Vector store reset successfully")

        return {
            "status": "success",
            "message": "Vector store reset successfully",
        }
    except Exception as e:
        logger.error(f"Failed to reset vector store: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset vector store: {str(e)}",
        )
