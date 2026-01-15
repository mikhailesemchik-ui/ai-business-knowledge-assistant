"""Chat session management API endpoints."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.auth import verify_api_key
from app.deps import get_chat_repository
from app.storage.chat_repo import ChatRepository
from app.storage.models import (
    ChatMessage,
    ChatSession,
    ChatSessionWithMessages,
    MessageCreate,
)

router = APIRouter(prefix="/chat")
logger = logging.getLogger(__name__)


@router.post(
    "/sessions",
    response_model=ChatSession,
    status_code=status.HTTP_201_CREATED,
    summary="Create new chat session",
)
async def create_session(
    repo: ChatRepository = Depends(get_chat_repository),
):
    """Create a new chat session."""
    try:
        session = await repo.create_session()
        logger.info(f"Created chat session: {session.session_id}")
        return session
    except Exception as e:
        logger.error(f"Failed to create session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}",
        )


@router.get(
    "/sessions",
    response_model=list[ChatSession],
    summary="List chat sessions",
)
async def list_sessions(
    limit: int = 50,
    offset: int = 0,
    repo: ChatRepository = Depends(get_chat_repository),
):
    """List all chat sessions ordered by last activity."""
    try:
        sessions = await repo.list_sessions(limit=limit, offset=offset)
        return sessions
    except Exception as e:
        logger.error(f"Failed to list sessions: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list sessions: {str(e)}",
        )


@router.get(
    "/sessions/{session_id}",
    response_model=ChatSessionWithMessages,
    summary="Get session with messages",
)
async def get_session(
    session_id: str,
    repo: ChatRepository = Depends(get_chat_repository),
):
    """Get a chat session with all its messages."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session ID format",
        )

    try:
        session = await repo.get_session_with_messages(session_uuid)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found",
            )
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session: {str(e)}",
        )


@router.post(
    "/sessions/{session_id}/messages",
    response_model=ChatMessage,
    status_code=status.HTTP_201_CREATED,
    summary="Add message to session",
)
async def add_message(
    session_id: str,
    message_data: MessageCreate,
    repo: ChatRepository = Depends(get_chat_repository),
):
    """Add a message to a chat session."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session ID format",
        )

    # Verify session exists
    session = await repo.get_session(session_uuid)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found",
        )

    # Create full ChatMessage from input
    message = ChatMessage(
        session_id=session_uuid,
        role=message_data.role,
        content=message_data.content,
        sources=message_data.sources,
    )

    try:
        saved_message = await repo.add_message(message)
        logger.info(
            f"Added message to session {session_id}: {saved_message.message_id}"
        )
        return saved_message
    except Exception as e:
        logger.error(f"Failed to add message: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add message: {str(e)}",
        )


@router.patch(
    "/sessions/{session_id}/title",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Update session title",
)
async def update_title(
    session_id: str,
    title: str,
    repo: ChatRepository = Depends(get_chat_repository),
):
    """Update the title of a chat session."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session ID format",
        )

    # Verify session exists
    session = await repo.get_session(session_uuid)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found",
        )

    try:
        await repo.update_session_title(session_uuid, title)
        logger.info(f"Updated title for session {session_id}")
        return None
    except Exception as e:
        logger.error(f"Failed to update title: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update title: {str(e)}",
        )


@router.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete chat session",
    dependencies=[Depends(verify_api_key)],
)
async def delete_session(
    session_id: str,
    repo: ChatRepository = Depends(get_chat_repository),
):
    """Delete a chat session and all its messages."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session ID format",
        )

    # Verify session exists
    session = await repo.get_session(session_uuid)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found",
        )

    try:
        await repo.delete_session(session_uuid)
        logger.info(f"Deleted session {session_id}")
        return None
    except Exception as e:
        logger.error(f"Failed to delete session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}",
        )
