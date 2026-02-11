from __future__ import annotations

from pathlib import Path

from app.parsers.base import BaseParser
from app.parsers.docx_parser import DOCXParser
from app.parsers.markdown_parser import MarkdownParser
from app.parsers.pdf_parser import PDFParser
from app.parsers.txt_parser import TXTParser


class ParserRegistry:
    """Central registry for all document parsers."""

    def __init__(self):
        self._parsers: dict[str, BaseParser] = {}

    def register(self, extension: str, parser: BaseParser) -> None:
        """Register a parser for a file extension (e.g., '.pdf')."""
        ext = extension if extension.startswith(".") else f".{extension}"
        self._parsers[ext] = parser

    def get_parser(self, file_path: Path) -> BaseParser | None:
        """Get the appropriate parser for a file based on its extension."""
        ext = file_path.suffix.lower()
        return self._parsers.get(ext)

    def get_parser_by_extension(self, extension: str) -> BaseParser | None:
        ext = extension if extension.startswith(".") else f".{extension}"
        return self._parsers.get(ext)

    def supported_extensions(self) -> list[str]:
        return list(self._parsers.keys())

    def parser_info(self) -> dict[str, dict]:
        """Return info about all registered parsers."""
        info = {}
        for ext, parser in self._parsers.items():
            info[ext] = {
                "parser_class": parser.__class__.__name__,
                "status": "available",
            }
        return info


def create_default_registry() -> ParserRegistry:
    """Create a registry with all built-in parsers."""
    registry = ParserRegistry()

    pdf_parser = PDFParser()
    docx_parser = DOCXParser()
    txt_parser = TXTParser()
    md_parser = MarkdownParser()

    registry.register(".pdf", pdf_parser)
    registry.register(".docx", docx_parser)
    registry.register(".txt", txt_parser)
    registry.register(".md", md_parser)

    return registry


# Global registry instance
default_registry = create_default_registry()
