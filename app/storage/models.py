"""Pydantic models for API requests/responses and internal data structures."""

from datetime import UTC, datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class DocumentType(str, Enum):
    """Supported document types."""

    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MARKDOWN = "md"


class DocumentMetadata(BaseModel):
    """Document metadata stored in SQLite."""

    doc_id: UUID = Field(default_factory=uuid4)
    filename: str = Field(..., min_length=1, max_length=255)
    original_filename: str = Field(..., min_length=1, max_length=255)
    file_type: str = Field(..., min_length=1, max_length=10)
    file_size: int = Field(..., gt=0)
    upload_date: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
    chunk_count: int = Field(default=0, ge=0)
    is_indexed: bool = Field(default=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    """Response after document upload."""

    doc_id: UUID
    filename: str
    status: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class DocumentListItem(BaseModel):
    """Single document in list view."""

    doc_id: UUID
    filename: str
    file_type: str
    file_size: int
    upload_date: datetime
    is_indexed: bool


class QuestionRequest(BaseModel):
    """Input for /ask endpoint."""

    question: str = Field(..., min_length=1, max_length=1000)
    doc_ids: Optional[list[UUID]] = Field(default=None)
    top_k: Optional[int] = Field(default=None, gt=0, le=20)
    temperature: Optional[float] = Field(default=0.0, ge=0.0, le=1.0)


class SourceReference(BaseModel):
    """Source citation in answer."""

    doc_id: UUID
    doc_name: str
    chunk_text: str = Field(..., max_length=500)
    page_number: Optional[int] = Field(default=None)
    relevance_score: float = Field(..., ge=0.0, le=1.0)


class AnswerResponse(BaseModel):
    """Output from /ask endpoint."""

    answer: str
    sources: list[SourceReference] = Field(default_factory=list)
    processing_time: float = Field(default=0.0, ge=0.0)


class DocumentChunk(BaseModel):
    """Internal representation of text chunk."""

    chunk_id: UUID = Field(default_factory=uuid4)
    doc_id: UUID
    content: str = Field(..., min_length=1)
    chunk_index: int = Field(..., ge=0)
    page_number: Optional[int] = Field(default=None)
    metadata: dict[str, Any] = Field(default_factory=dict)


# Chat Models
class ChatSession(BaseModel):
    """Chat session metadata."""

    session_id: UUID = Field(default_factory=uuid4)
    title: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_active: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ChatMessage(BaseModel):
    """Individual chat message."""

    message_id: UUID = Field(default_factory=uuid4)
    session_id: UUID
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1)
    sources: Optional[list[SourceReference]] = Field(default=None)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class MessageCreate(BaseModel):
    """Input for creating a message."""

    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1)
    sources: Optional[list[SourceReference]] = Field(default=None)


class ChatSessionWithMessages(BaseModel):
    """Chat session with its messages."""

    session: ChatSession
    messages: list[ChatMessage] = Field(default_factory=list)
