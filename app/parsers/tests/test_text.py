"""Tests for text parser."""

import tempfile
from pathlib import Path

import pytest

from app.parsers.text import TextParser


@pytest.fixture
def parser():
    """Create text parser instance."""
    return TextParser()


@pytest.fixture
def sample_text_file():
    """Create temporary text file."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write("This is line 1\n")
        f.write("This is line 2\n")
        f.write("This is line 3")
        temp_path = Path(f.name)
    yield temp_path
    temp_path.unlink()


@pytest.fixture
def empty_text_file():
    """Create empty text file."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        temp_path = Path(f.name)
    yield temp_path
    temp_path.unlink()


def test_parse_success(parser, sample_text_file):
    """Test parsing valid text file."""
    content = parser.parse(sample_text_file)

    assert "This is line 1" in content
    assert "This is line 2" in content
    assert "This is line 3" in content


def test_parse_empty_file_raises_error(parser, empty_text_file):
    """Test that parsing empty file raises ValueError."""
    with pytest.raises(ValueError, match="empty"):
        parser.parse(empty_text_file)


def test_parse_non_existent_file_raises_error(parser):
    """Test that parsing non-existent file raises ValueError."""
    non_existent = Path("non_existent_file.txt")

    with pytest.raises(ValueError):
        parser.parse(non_existent)


def test_parse_with_metadata(parser, sample_text_file):
    """Test parsing with metadata."""
    result = parser.parse_with_metadata(sample_text_file)

    assert "content" in result
    assert "metadata" in result
    assert result["metadata"]["line_count"] == 3
    assert "This is line 1" in result["content"]


def test_parse_markdown_file(parser):
    """Test parsing Markdown file (same as text)."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8"
    ) as f:
        f.write("# Heading\n\n")
        f.write("This is a paragraph.\n")
        temp_path = Path(f.name)

    try:
        content = parser.parse(temp_path)

        assert "# Heading" in content
        assert "paragraph" in content
    finally:
        temp_path.unlink()


def test_parse_with_special_characters(parser):
    """Test parsing text with special characters."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write("Special chars: é ñ ü © ® ™\n")
        f.write("Symbols: @#$%^&*()\n")
        temp_path = Path(f.name)

    try:
        content = parser.parse(temp_path)

        assert "é" in content
        assert "@#$%^&*()" in content
    finally:
        temp_path.unlink()
