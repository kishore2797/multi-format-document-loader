from __future__ import annotations

import time
from pathlib import Path

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

from app.models.document import (
    DocumentContent,
    DocumentMetadata,
    ParsingInfo,
    Section,
)
from app.parsers.base import BaseParser, ParseResult


class PDFParser(BaseParser):
    def supported_extensions(self) -> list[str]:
        return [".pdf"]

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        is_valid, error = super().validate(file_path)
        if not is_valid:
            return is_valid, error

        # Check PDF magic bytes
        with open(file_path, "rb") as f:
            header = f.read(5)
            if header != b"%PDF-":
                return False, "Invalid PDF file (bad header)"

        # Try opening with PyPDF2
        try:
            reader = PdfReader(str(file_path))
            if reader.is_encrypted:
                return False, "PASSWORD_PROTECTED"
        except PdfReadError:
            return False, "CORRUPT_FILE"
        except Exception as e:
            return False, f"Validation error: {str(e)}"

        return True, None

    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        start_time = time.time()
        warnings: list[str] = []

        reader = PdfReader(str(file_path))
        info = reader.metadata

        pages_text: list[str] = []
        sections: list[Section] = []

        for i, page in enumerate(reader.pages):
            try:
                text = page.extract_text() or ""
                pages_text.append(text)
                sections.append(
                    Section(
                        heading=f"Page {i + 1}",
                        level=1,
                        text=text.strip(),
                        section_type="page",
                    )
                )
            except Exception as e:
                warnings.append(f"Failed to extract text from page {i + 1}: {str(e)}")
                pages_text.append("")

        full_text = "\n\n".join(pages_text).strip()
        word_count = len(full_text.split()) if full_text else 0

        metadata = DocumentMetadata(
            title=info.title if info else None,
            author=info.author if info else None,
            created_date=str(info.creation_date) if info and info.creation_date else None,
            modified_date=str(info.modification_date) if info and info.modification_date else None,
            page_count=len(reader.pages),
            word_count=word_count,
            char_count=len(full_text),
            file_size=file_path.stat().st_size,
        )

        content = DocumentContent(full_text=full_text, sections=sections)

        elapsed = (time.time() - start_time) * 1000
        parsing_info = ParsingInfo(
            parser_used="pypdf2",
            fallback_used=False,
            warnings=warnings,
            processing_time_ms=round(elapsed, 2),
        )

        return ParseResult(content=content, metadata=metadata, parsing_info=parsing_info)
