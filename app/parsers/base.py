"""Abstract base class for document parsers."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class BaseParser(ABC):
    """Abstract base class for document parsers."""

    @abstractmethod
    def parse(self, file_path: Path) -> str:
        """
        Parse document and return full text content.

        Args:
            file_path: Path to document file

        Returns:
            Full text content of document

        Raises:
            ValueError: If file cannot be parsed
        """
        pass

    @abstractmethod
    def parse_with_metadata(self, file_path: Path) -> dict[str, Any]:
        """
        Parse document and return text with metadata.

        Args:
            file_path: Path to document file

        Returns:
            Dictionary with 'content' and 'metadata' keys.
            metadata may include: page_count, pages (list of page texts)

        Raises:
            ValueError: If file cannot be parsed
        """
        pass
