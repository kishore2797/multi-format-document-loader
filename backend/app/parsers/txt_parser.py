from __future__ import annotations

import time
from pathlib import Path

import chardet

from app.models.document import (
    DocumentContent,
    DocumentMetadata,
    ParsingInfo,
    Section,
)
from app.parsers.base import BaseParser, ParseResult


class TXTParser(BaseParser):
    def supported_extensions(self) -> list[str]:
        return [".txt"]

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        is_valid, error = super().validate(file_path)
        if not is_valid:
            return is_valid, error

        # Try to detect encoding
        with open(file_path, "rb") as f:
            raw = f.read()
            result = chardet.detect(raw)
            if result["encoding"] is None:
                return False, "ENCODING_ERROR"

        return True, None

    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        start_time = time.time()
        warnings: list[str] = []
        force_encoding = kwargs.get("force_encoding")

        with open(file_path, "rb") as f:
            raw = f.read()

        # Detect or use forced encoding
        if force_encoding:
            encoding = force_encoding
        else:
            detected = chardet.detect(raw)
            encoding = detected.get("encoding", "utf-8") or "utf-8"
            confidence = detected.get("confidence", 0)
            if confidence < 0.7:
                warnings.append(
                    f"Low encoding confidence ({confidence:.0%}) for {encoding}. "
                    "Content may be garbled."
                )

        try:
            text = raw.decode(encoding, errors="replace")
        except (UnicodeDecodeError, LookupError):
            text = raw.decode("utf-8", errors="replace")
            warnings.append(f"Failed to decode with {encoding}, fell back to utf-8")
            encoding = "utf-8"

        # Strip BOM
        if text.startswith("\ufeff"):
            text = text[1:]

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Build sections from paragraphs (double newline separated)
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        sections = [
            Section(
                heading=None,
                level=0,
                text=p,
                section_type="paragraph",
            )
            for p in paragraphs
        ]

        full_text = text.strip()
        lines = full_text.split("\n")

        metadata = DocumentMetadata(
            word_count=len(full_text.split()) if full_text else 0,
            char_count=len(full_text),
            line_count=len(lines),
            file_size=file_path.stat().st_size,
            encoding=encoding,
        )

        content = DocumentContent(full_text=full_text, sections=sections)

        elapsed = (time.time() - start_time) * 1000
        parsing_info = ParsingInfo(
            parser_used="txt-native",
            fallback_used=False,
            warnings=warnings,
            processing_time_ms=round(elapsed, 2),
        )

        return ParseResult(content=content, metadata=metadata, parsing_info=parsing_info)
