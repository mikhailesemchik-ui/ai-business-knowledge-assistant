"""Dependency injection for FastAPI."""

from functools import lru_cache

from app.config import get_settings
from app.core.llm import LLMClient
from app.core.rag import RAGPipeline
from app.storage.chat_repo import ChatRepository
from app.storage.repo import DocumentRepository
from app.storage.vectorstore import VectorStoreManager


@lru_cache()
def get_document_repository() -> DocumentRepository:
    """
    Get document repository instance.

    Returns:
        DocumentRepository singleton
    """
    settings = get_settings()
    repo = DocumentRepository(settings.metadata_db)
    return repo


@lru_cache()
def get_chat_repository() -> ChatRepository:
    """
    Get chat repository instance.

    Returns:
        ChatRepository singleton
    """
    settings = get_settings()
    repo = ChatRepository(settings.metadata_db)
    return repo


@lru_cache()
def get_vector_store() -> VectorStoreManager:
    """
    Get vector store manager instance.

    Returns:
        VectorStoreManager singleton
    """
    settings = get_settings()
    manager = VectorStoreManager(str(settings.index_dir))
    manager.initialize()
    return manager


@lru_cache()
def get_llm_client() -> LLMClient:
    """
    Get LLM client instance.

    Returns:
        LLMClient singleton
    """
    settings = get_settings()
    return LLMClient(settings.openai_api_key, settings.openai_model)


@lru_cache()
def get_rag_pipeline() -> RAGPipeline:
    """
    Get RAG pipeline instance.

    Returns:
        RAGPipeline singleton
    """
    settings = get_settings()
    vector_store = get_vector_store()
    llm_client = get_llm_client()
    return RAGPipeline(
        vector_store=vector_store,
        llm_client=llm_client,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
