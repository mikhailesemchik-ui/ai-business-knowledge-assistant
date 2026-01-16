"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.deps import get_chat_repository, get_document_repository

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    settings = get_settings()

    # Create data directories
    settings.docs_dir.mkdir(parents=True, exist_ok=True)
    settings.index_dir.mkdir(parents=True, exist_ok=True)
    Path(settings.metadata_db).parent.mkdir(parents=True, exist_ok=True)

    # Initialize databases
    doc_repo = get_document_repository()
    await doc_repo.initialize()

    chat_repo = get_chat_repository()
    await chat_repo.initialize()

    logger.info("Application startup complete")
    logger.info(f"Docs directory: {settings.docs_dir}")
    logger.info(f"Index directory: {settings.index_dir}")
    logger.info(f"Database: {settings.metadata_db}")

    yield

    # Shutdown
    logger.info("Application shutdown")


app = FastAPI(
    title="AI Business Knowledge Assistant",
    description="RAG-based assistant for internal documents",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Dict with status and service information
    """
    return {
        "status": "healthy",
        "service": "ai-business-knowledge-assistant",
        "version": "0.1.0",
    }


# Include routers
from app.routers import chat, docs, qa, system  # noqa: E402

app.include_router(docs.router, prefix="/api/v1", tags=["documents"])
app.include_router(qa.router, prefix="/api/v1", tags=["qa"])
app.include_router(system.router, prefix="/api/v1", tags=["system"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
