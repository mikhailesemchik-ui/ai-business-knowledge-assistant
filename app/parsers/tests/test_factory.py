"""Tests for parser factory."""

import pytest

from app.parsers import get_parser
from app.parsers.docx import DOCXParser
from app.parsers.pdf import PDFParser
from app.parsers.text import TextParser


def test_get_parser_pdf():
    """Test getting PDF parser."""
    parser = get_parser("pdf")
    assert isinstance(parser, PDFParser)


def test_get_parser_docx():
    """Test getting DOCX parser."""
    parser = get_parser("docx")
    assert isinstance(parser, DOCXParser)


def test_get_parser_txt():
    """Test getting text parser for TXT."""
    parser = get_parser("txt")
    assert isinstance(parser, TextParser)


def test_get_parser_md():
    """Test getting text parser for Markdown."""
    parser = get_parser("md")
    assert isinstance(parser, TextParser)


def test_get_parser_case_insensitive():
    """Test that file type matching is case insensitive."""
    parser_upper = get_parser("PDF")
    parser_lower = get_parser("pdf")
    parser_mixed = get_parser("PdF")

    assert isinstance(parser_upper, PDFParser)
    assert isinstance(parser_lower, PDFParser)
    assert isinstance(parser_mixed, PDFParser)


def test_get_parser_strips_leading_dot():
    """Test that leading dot is stripped from extension."""
    parser = get_parser(".pdf")
    assert isinstance(parser, PDFParser)


def test_get_parser_unsupported_type_raises_error():
    """Test that unsupported file type raises ValueError."""
    with pytest.raises(ValueError, match="Unsupported file type"):
        get_parser("exe")


def test_get_parser_error_message_lists_supported_types():
    """Test that error message lists supported types."""
    with pytest.raises(ValueError, match="pdf"):
        get_parser("invalid")

    with pytest.raises(ValueError, match="docx"):
        get_parser("invalid")

    with pytest.raises(ValueError, match="txt"):
        get_parser("invalid")


def test_get_parser_returns_new_instance():
    """Test that each call returns a new parser instance."""
    parser1 = get_parser("pdf")
    parser2 = get_parser("pdf")

    assert parser1 is not parser2
