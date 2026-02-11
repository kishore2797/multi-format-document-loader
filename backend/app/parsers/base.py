from __future__ import annotations

import abc
from pathlib import Path

from app.models.document import DocumentContent, DocumentMetadata, ParsingInfo


class ParseResult:
    """Result returned by a parser."""

    def __init__(
        self,
        content: DocumentContent,
        metadata: DocumentMetadata,
        parsing_info: ParsingInfo,
    ):
        self.content = content
        self.metadata = metadata
        self.parsing_info = parsing_info


class BaseParser(abc.ABC):
    """Abstract base class for all document parsers."""

    @abc.abstractmethod
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions (e.g., ['.pdf'])."""
        ...

    @abc.abstractmethod
    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        """Parse a document and return structured content."""
        ...

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        """Validate file integrity. Returns (is_valid, error_message)."""
        if not file_path.exists():
            return False, "File does not exist"
        if file_path.stat().st_size == 0:
            return False, "File is empty"
        return True, None
