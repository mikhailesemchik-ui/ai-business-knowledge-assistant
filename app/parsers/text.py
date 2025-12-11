"""Parser for plain text and Markdown files."""

from pathlib import Path
from typing import Any

from app.parsers.base import BaseParser


class TextParser(BaseParser):
    """Parser for plain text and Markdown files."""

    def parse(self, file_path: Path) -> str:
        """
        Read text file content.

        Args:
            file_path: Path to text file

        Returns:
            Full text content

        Raises:
            ValueError: If file cannot be read
        """
        try:
            # Try UTF-8 first
            text = file_path.read_text(encoding="utf-8")

            if not text.strip():
                raise ValueError(f"File is empty: {file_path}")

            return text

        except UnicodeDecodeError:
            # Try other common encodings
            for encoding in ["latin-1", "cp1252"]:
                try:
                    text = file_path.read_text(encoding=encoding)
                    if not text.strip():
                        raise ValueError(f"File is empty: {file_path}")
                    return text
                except UnicodeDecodeError:
                    continue

            raise ValueError(
                f"Failed to decode text file with common encodings: "
                f"{file_path}"
            )
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Failed to read text file {file_path}: {str(e)}")

    def parse_with_metadata(self, file_path: Path) -> dict[str, Any]:
        """
        Read text with line count metadata.

        Args:
            file_path: Path to text file

        Returns:
            Dictionary with:
                - content: full text
                - metadata: dict with line_count

        Raises:
            ValueError: If file cannot be read
        """
        text = self.parse(file_path)
        line_count = len(text.splitlines())

        return {
            "content": text,
            "metadata": {"line_count": line_count},
        }
