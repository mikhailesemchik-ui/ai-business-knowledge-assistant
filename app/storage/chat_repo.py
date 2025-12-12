"""Repository for chat session and message persistence using SQLite."""

import json
from datetime import UTC, datetime
from typing import Optional
from uuid import UUID

import aiosqlite

from app.storage.models import ChatMessage, ChatSession, ChatSessionWithMessages


class ChatRepository:
    """Repository for chat operations."""

    def __init__(self, db_path: str):
        """
        Initialize repository with database path.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path

    async def initialize(self) -> None:
        """Create database schema if not exists."""
        async with aiosqlite.connect(self.db_path) as db:
            # Chat sessions table
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    session_id TEXT PRIMARY KEY,
                    title TEXT,
                    created_at TEXT NOT NULL,
                    last_active TEXT NOT NULL
                )
                """
            )

            # Chat messages table
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    message_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    sources TEXT,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id)
                        ON DELETE CASCADE
                )
                """
            )

            # Indexes
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_session_last_active
                ON chat_sessions(last_active DESC)
                """
            )
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_message_session
                ON chat_messages(session_id, timestamp)
                """
            )

            await db.commit()

    async def create_session(
        self, session: Optional[ChatSession] = None
    ) -> ChatSession:
        """
        Create new chat session.

        Args:
            session: Optional session to create, creates new if None

        Returns:
            ChatSession: Created session
        """
        if session is None:
            session = ChatSession()

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO chat_sessions (
                    session_id, title, created_at, last_active
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    str(session.session_id),
                    session.title,
                    session.created_at.isoformat(),
                    session.last_active.isoformat(),
                ),
            )
            await db.commit()

        return session

    async def get_session(self, session_id: UUID) -> Optional[ChatSession]:
        """
        Get session by ID.

        Args:
            session_id: Session UUID

        Returns:
            ChatSession or None if not found
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT session_id, title, created_at, last_active
                FROM chat_sessions
                WHERE session_id = ?
                """,
                (str(session_id),),
            ) as cursor:
                row = await cursor.fetchone()
                if not row:
                    return None

                return ChatSession(
                    session_id=UUID(row[0]),
                    title=row[1],
                    created_at=datetime.fromisoformat(row[2]),
                    last_active=datetime.fromisoformat(row[3]),
                )

    async def list_sessions(
        self, limit: int = 50, offset: int = 0
    ) -> list[ChatSession]:
        """
        List all sessions ordered by last_active.

        Args:
            limit: Maximum number of sessions to return
            offset: Number of sessions to skip

        Returns:
            List of ChatSession
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT session_id, title, created_at, last_active
                FROM chat_sessions
                ORDER BY last_active DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ) as cursor:
                rows = await cursor.fetchall()

                return [
                    ChatSession(
                        session_id=UUID(row[0]),
                        title=row[1],
                        created_at=datetime.fromisoformat(row[2]),
                        last_active=datetime.fromisoformat(row[3]),
                    )
                    for row in rows
                ]

    async def update_session_activity(self, session_id: UUID) -> None:
        """
        Update session's last_active timestamp.

        Args:
            session_id: Session UUID
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE chat_sessions
                SET last_active = ?
                WHERE session_id = ?
                """,
                (datetime.now(UTC).isoformat(), str(session_id)),
            )
            await db.commit()

    async def update_session_title(
        self, session_id: UUID, title: str
    ) -> None:
        """
        Update session title.

        Args:
            session_id: Session UUID
            title: New title
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE chat_sessions
                SET title = ?
                WHERE session_id = ?
                """,
                (title, str(session_id)),
            )
            await db.commit()

    async def delete_session(self, session_id: UUID) -> None:
        """
        Delete session and all its messages.

        Args:
            session_id: Session UUID
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM chat_sessions WHERE session_id = ?",
                (str(session_id),),
            )
            await db.commit()

    async def add_message(self, message: ChatMessage) -> ChatMessage:
        """
        Add message to session.

        Args:
            message: ChatMessage to add

        Returns:
            ChatMessage: Added message
        """
        # Serialize sources to JSON if present
        sources_json = None
        if message.sources:
            sources_json = json.dumps(
                [source.model_dump(mode="json") for source in message.sources]
            )

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO chat_messages (
                    message_id, session_id, role, content, sources, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(message.message_id),
                    str(message.session_id),
                    message.role,
                    message.content,
                    sources_json,
                    message.timestamp.isoformat(),
                ),
            )
            await db.commit()

        # Update session activity
        await self.update_session_activity(message.session_id)

        return message

    async def get_messages(
        self, session_id: UUID, limit: int = 100
    ) -> list[ChatMessage]:
        """
        Get all messages for a session.

        Args:
            session_id: Session UUID
            limit: Maximum number of messages

        Returns:
            List of ChatMessage ordered by timestamp
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT message_id, session_id, role, content, sources, timestamp
                FROM chat_messages
                WHERE session_id = ?
                ORDER BY timestamp ASC
                LIMIT ?
                """,
                (str(session_id), limit),
            ) as cursor:
                rows = await cursor.fetchall()

                messages = []
                for row in rows:
                    # Deserialize sources if present
                    sources = None
                    if row[4]:
                        from app.storage.models import SourceReference

                        sources_data = json.loads(row[4])
                        sources = [
                            SourceReference(**s) for s in sources_data
                        ]

                    messages.append(
                        ChatMessage(
                            message_id=UUID(row[0]),
                            session_id=UUID(row[1]),
                            role=row[2],
                            content=row[3],
                            sources=sources,
                            timestamp=datetime.fromisoformat(row[5]),
                        )
                    )

                return messages

    async def get_session_with_messages(
        self, session_id: UUID
    ) -> Optional[ChatSessionWithMessages]:
        """
        Get session with all its messages.

        Args:
            session_id: Session UUID

        Returns:
            ChatSessionWithMessages or None if session not found
        """
        session = await self.get_session(session_id)
        if not session:
            return None

        messages = await self.get_messages(session_id)

        return ChatSessionWithMessages(session=session, messages=messages)
