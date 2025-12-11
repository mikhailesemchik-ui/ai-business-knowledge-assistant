"""Repository for document metadata persistence using SQLite."""

from datetime import UTC, datetime
from typing import Optional
from uuid import UUID

import aiosqlite

from app.storage.models import DocumentMetadata


class DocumentRepository:
    """Repository for document metadata operations."""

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
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    upload_date TEXT NOT NULL,
                    chunk_count INTEGER DEFAULT 0,
                    is_indexed INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_upload_date
                ON documents(upload_date)
                """
            )
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_is_indexed
                ON documents(is_indexed)
                """
            )
            await db.commit()

    async def create(self, metadata: DocumentMetadata) -> DocumentMetadata:
        """
        Insert new document metadata.

        Args:
            metadata: Document metadata to insert

        Returns:
            DocumentMetadata: Created metadata

        Raises:
            Exception: If database operation fails
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO documents (
                    doc_id, filename, original_filename, file_type,
                    file_size, upload_date, chunk_count, is_indexed,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(metadata.doc_id),
                    metadata.filename,
                    metadata.original_filename,
                    metadata.file_type,
                    metadata.file_size,
                    metadata.upload_date.isoformat(),
                    metadata.chunk_count,
                    1 if metadata.is_indexed else 0,
                    metadata.created_at.isoformat(),
                    metadata.updated_at.isoformat(),
                ),
            )
            await db.commit()
        return metadata

    async def get_by_id(self, doc_id: UUID) -> Optional[DocumentMetadata]:
        """
        Retrieve document by ID.

        Args:
            doc_id: Document UUID

        Returns:
            DocumentMetadata if found, None otherwise
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM documents WHERE doc_id = ?",
                (str(doc_id),),
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return self._row_to_metadata(row)
        return None

    async def list_all(
        self, skip: int = 0, limit: int = 100
    ) -> list[DocumentMetadata]:
        """
        List all documents with pagination.

        Args:
            skip: Number of documents to skip
            limit: Maximum number of documents to return

        Returns:
            List of DocumentMetadata
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """
                SELECT * FROM documents
                ORDER BY upload_date DESC
                LIMIT ? OFFSET ?
                """,
                (limit, skip),
            ) as cursor:
                rows = await cursor.fetchall()
                return [self._row_to_metadata(row) for row in rows]

    async def update_index_status(
        self, doc_id: UUID, is_indexed: bool, chunk_count: int
    ) -> None:
        """
        Update indexing status after processing.

        Args:
            doc_id: Document UUID
            is_indexed: Whether document is indexed
            chunk_count: Number of chunks created
        """
        now = datetime.now(UTC)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE documents
                SET is_indexed = ?, chunk_count = ?, updated_at = ?
                WHERE doc_id = ?
                """,
                (
                    1 if is_indexed else 0,
                    chunk_count,
                    now.isoformat(),
                    str(doc_id),
                ),
            )
            await db.commit()

    async def delete(self, doc_id: UUID) -> bool:
        """
        Delete document metadata.

        Args:
            doc_id: Document UUID

        Returns:
            True if deleted, False if not found
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "DELETE FROM documents WHERE doc_id = ?", (str(doc_id),)
            )
            await db.commit()
            return cursor.rowcount > 0

    async def exists(self, doc_id: UUID) -> bool:
        """
        Check if document exists.

        Args:
            doc_id: Document UUID

        Returns:
            True if document exists, False otherwise
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT 1 FROM documents WHERE doc_id = ? LIMIT 1",
                (str(doc_id),),
            ) as cursor:
                row = await cursor.fetchone()
                return row is not None

    def _row_to_metadata(self, row: aiosqlite.Row) -> DocumentMetadata:
        """
        Convert database row to DocumentMetadata.

        Args:
            row: Database row

        Returns:
            DocumentMetadata object
        """
        return DocumentMetadata(
            doc_id=UUID(row["doc_id"]),
            filename=row["filename"],
            original_filename=row["original_filename"],
            file_type=row["file_type"],
            file_size=row["file_size"],
            upload_date=datetime.fromisoformat(row["upload_date"]),
            chunk_count=row["chunk_count"],
            is_indexed=bool(row["is_indexed"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
