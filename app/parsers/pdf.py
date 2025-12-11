"""Parser for PDF documents using PyPDF2."""

from pathlib import Path
from typing import Any

from PyPDF2 import PdfReader

from app.parsers.base import BaseParser


class PDFParser(BaseParser):
    """Parser for PDF documents."""

    def parse(self, file_path: Path) -> str:
        """
        Extract all text from PDF.

        Args:
            file_path: Path to PDF file

        Returns:
            Full text content of PDF

        Raises:
            ValueError: If PDF cannot be parsed or has no extractable text
        """
        try:
            reader = PdfReader(str(file_path))

            if len(reader.pages) == 0:
                raise ValueError(f"PDF has no pages: {file_path}")

            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

            full_text = "\n\n".join(text_parts)

            if not full_text.strip():
                raise ValueError(
                    f"No extractable text found in PDF: {file_path}"
                )

            return full_text

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Failed to parse PDF {file_path}: {str(e)}")

    def parse_with_metadata(self, file_path: Path) -> dict[str, Any]:
        """
        Extract text with page information.

        Args:
            file_path: Path to PDF file

        Returns:
            Dictionary with:
                - content: full text
                - metadata: dict with page_count and pages list

        Raises:
            ValueError: If PDF cannot be parsed
        """
        try:
            reader = PdfReader(str(file_path))

            if len(reader.pages) == 0:
                raise ValueError(f"PDF has no pages: {file_path}")

            pages = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    pages.append(
                        {"page_number": i + 1, "content": page_text}
                    )

            full_text = "\n\n".join(p["content"] for p in pages)

            if not full_text.strip():
                raise ValueError(
                    f"No extractable text found in PDF: {file_path}"
                )

            return {
                "content": full_text,
                "metadata": {"page_count": len(reader.pages), "pages": pages},
            }

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Failed to parse PDF {file_path}: {str(e)}")
