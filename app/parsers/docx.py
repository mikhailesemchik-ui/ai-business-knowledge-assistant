"""Parser for DOCX documents using python-docx."""

from pathlib import Path
from typing import Any

from docx import Document

from app.parsers.base import BaseParser


class DOCXParser(BaseParser):
    """Parser for DOCX documents."""

    def parse(self, file_path: Path) -> str:
        """
        Extract all text from DOCX.

        Args:
            file_path: Path to DOCX file

        Returns:
            Full text content of DOCX

        Raises:
            ValueError: If DOCX cannot be parsed
        """
        try:
            doc = Document(str(file_path))

            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

            if not paragraphs:
                raise ValueError(
                    f"No text content found in DOCX: {file_path}"
                )

            return "\n".join(paragraphs)

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Failed to parse DOCX {file_path}: {str(e)}")

    def parse_with_metadata(self, file_path: Path) -> dict[str, Any]:
        """
        Extract text with paragraph structure.

        Args:
            file_path: Path to DOCX file

        Returns:
            Dictionary with:
                - content: full text
                - metadata: dict with paragraph_count

        Raises:
            ValueError: If DOCX cannot be parsed
        """
        try:
            doc = Document(str(file_path))

            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

            if not paragraphs:
                raise ValueError(
                    f"No text content found in DOCX: {file_path}"
                )

            full_text = "\n".join(paragraphs)

            return {
                "content": full_text,
                "metadata": {"paragraph_count": len(paragraphs)},
            }

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Failed to parse DOCX {file_path}: {str(e)}")
