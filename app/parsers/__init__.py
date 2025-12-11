"""Parser factory for document parsing."""

from app.parsers.base import BaseParser
from app.parsers.docx import DOCXParser
from app.parsers.pdf import PDFParser
from app.parsers.text import TextParser


def get_parser(file_type: str) -> BaseParser:
    """
    Get appropriate parser for file type.

    Args:
        file_type: File extension (pdf, docx, txt, md)

    Returns:
        Parser instance

    Raises:
        ValueError: If file type not supported
    """
    parsers: dict[str, type[BaseParser]] = {
        "pdf": PDFParser,
        "docx": DOCXParser,
        "txt": TextParser,
        "md": TextParser,
    }

    file_type_lower = file_type.lower().lstrip(".")

    if file_type_lower not in parsers:
        supported = ", ".join(parsers.keys())
        raise ValueError(
            f"Unsupported file type: {file_type}. "
            f"Supported types: {supported}"
        )

    return parsers[file_type_lower]()


__all__ = ["get_parser", "BaseParser", "PDFParser", "DOCXParser", "TextParser"]
