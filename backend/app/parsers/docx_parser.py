from __future__ import annotations

import time
import zipfile
from pathlib import Path

from docx import Document as DocxDocument
from docx.opc.exceptions import PackageNotFoundError

from app.models.document import (
    DocumentContent,
    DocumentMetadata,
    ParsingInfo,
    Section,
)
from app.parsers.base import BaseParser, ParseResult


HEADING_STYLES = {
    "Heading 1": 1,
    "Heading 2": 2,
    "Heading 3": 3,
    "Heading 4": 4,
    "Heading 5": 5,
    "Heading 6": 6,
    "Title": 1,
}


class DOCXParser(BaseParser):
    def supported_extensions(self) -> list[str]:
        return [".docx"]

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        is_valid, error = super().validate(file_path)
        if not is_valid:
            return is_valid, error

        # DOCX is a ZIP archive
        if not zipfile.is_zipfile(str(file_path)):
            return False, "CORRUPT_FILE"

        try:
            with zipfile.ZipFile(str(file_path), "r") as z:
                if "word/document.xml" not in z.namelist():
                    return False, "CORRUPT_FILE"
        except zipfile.BadZipFile:
            return False, "CORRUPT_FILE"

        return True, None

    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        start_time = time.time()
        warnings: list[str] = []
        preserve_styles = kwargs.get("preserve_styles", True)

        try:
            doc = DocxDocument(str(file_path))
        except PackageNotFoundError:
            raise ValueError("CORRUPT_FILE")

        paragraphs_text: list[str] = []
        sections: list[Section] = []
        current_section: Section | None = None

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            style_name = para.style.name if para.style else "Normal"
            heading_level = HEADING_STYLES.get(style_name, 0)

            if heading_level > 0:
                # Save previous section
                if current_section:
                    sections.append(current_section)
                current_section = Section(
                    heading=text,
                    level=heading_level,
                    text="",
                    section_type="heading",
                )
            else:
                if current_section:
                    current_section.text += text + "\n"
                else:
                    # Text before any heading
                    current_section = Section(
                        heading=None,
                        level=0,
                        text=text + "\n",
                        section_type="body",
                    )

            paragraphs_text.append(text)

        # Append last section
        if current_section:
            current_section.text = current_section.text.strip()
            sections.append(current_section)

        # Extract tables
        for i, table in enumerate(doc.tables):
            try:
                table_text_parts: list[str] = []
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    table_text_parts.append(row_text)
                table_text = "\n".join(table_text_parts)
                sections.append(
                    Section(
                        heading=f"Table {i + 1}",
                        level=0,
                        text=table_text,
                        section_type="table",
                    )
                )
                paragraphs_text.append(table_text)
            except Exception as e:
                warnings.append(f"Failed to extract table {i + 1}: {str(e)}")

        full_text = "\n\n".join(paragraphs_text).strip()
        word_count = len(full_text.split()) if full_text else 0

        # Extract metadata from core properties
        core = doc.core_properties
        metadata = DocumentMetadata(
            title=core.title or None,
            author=core.author or None,
            created_date=str(core.created) if core.created else None,
            modified_date=str(core.modified) if core.modified else None,
            page_count=None,  # DOCX doesn't reliably expose page count
            word_count=word_count,
            char_count=len(full_text),
            file_size=file_path.stat().st_size,
        )

        content = DocumentContent(full_text=full_text, sections=sections)

        elapsed = (time.time() - start_time) * 1000
        parsing_info = ParsingInfo(
            parser_used="python-docx",
            fallback_used=False,
            warnings=warnings,
            processing_time_ms=round(elapsed, 2),
        )

        return ParseResult(content=content, metadata=metadata, parsing_info=parsing_info)
