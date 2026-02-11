from __future__ import annotations

import re
import time
from pathlib import Path

from markdown_it import MarkdownIt

from app.models.document import (
    DocumentContent,
    DocumentMetadata,
    ParsingInfo,
    Section,
)
from app.parsers.base import BaseParser, ParseResult


class MarkdownParser(BaseParser):
    def supported_extensions(self) -> list[str]:
        return [".md"]

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        return super().validate(file_path)

    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        start_time = time.time()
        warnings: list[str] = []

        text = file_path.read_text(encoding="utf-8", errors="replace")

        # Extract YAML frontmatter
        frontmatter: dict = {}
        body = text
        fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
        if fm_match:
            fm_raw = fm_match.group(1)
            body = text[fm_match.end():]
            for line in fm_raw.split("\n"):
                if ":" in line:
                    key, _, value = line.partition(":")
                    frontmatter[key.strip()] = value.strip()

        # Parse with markdown-it
        md = MarkdownIt()
        tokens = md.parse(body)

        sections: list[Section] = []
        current_section: Section | None = None
        plain_text_parts: list[str] = []

        i = 0
        while i < len(tokens):
            token = tokens[i]

            if token.type == "heading_open":
                # Save previous section
                if current_section:
                    current_section.text = current_section.text.strip()
                    sections.append(current_section)

                level = int(token.tag[1])  # h1 -> 1, h2 -> 2, etc.
                # Next token is the inline content
                heading_text = ""
                if i + 1 < len(tokens) and tokens[i + 1].type == "inline":
                    heading_text = tokens[i + 1].content
                    plain_text_parts.append(heading_text)

                current_section = Section(
                    heading=heading_text,
                    level=level,
                    text="",
                    section_type="heading",
                )
                i += 3  # skip heading_open, inline, heading_close
                continue

            elif token.type == "fence":
                # Code block
                lang = token.info.strip() if token.info else ""
                code_text = token.content
                label = f"Code ({lang})" if lang else "Code"
                if current_section:
                    current_section.text += f"\n[{label}]\n{code_text}\n"
                else:
                    sections.append(
                        Section(heading=label, level=0, text=code_text.strip(), section_type="code")
                    )
                plain_text_parts.append(code_text)

            elif token.type == "inline":
                content = token.content
                if current_section:
                    current_section.text += content + "\n"
                plain_text_parts.append(content)

            elif token.type == "paragraph_open":
                pass  # handled via inline

            i += 1

        # Append last section
        if current_section:
            current_section.text = current_section.text.strip()
            sections.append(current_section)

        # Build clean plain text (strip markdown syntax)
        full_text = body.strip()
        # Simple markdown stripping for plain text
        plain = re.sub(r"!\[.*?\]\(.*?\)", "", full_text)  # images
        plain = re.sub(r"\[([^\]]+)\]\(.*?\)", r"\1", plain)  # links
        plain = re.sub(r"[*_]{1,3}(.+?)[*_]{1,3}", r"\1", plain)  # bold/italic
        plain = re.sub(r"^#{1,6}\s+", "", plain, flags=re.MULTILINE)  # headings
        plain = re.sub(r"^[-*+]\s+", "", plain, flags=re.MULTILINE)  # list items
        plain = re.sub(r"^>\s+", "", plain, flags=re.MULTILINE)  # blockquotes
        plain = re.sub(r"`{1,3}.*?`{1,3}", "", plain, flags=re.DOTALL)  # code
        plain_text = plain.strip()

        word_count = len(plain_text.split()) if plain_text else 0

        metadata = DocumentMetadata(
            title=frontmatter.get("title"),
            author=frontmatter.get("author"),
            created_date=frontmatter.get("date"),
            word_count=word_count,
            char_count=len(plain_text),
            line_count=len(full_text.split("\n")),
            file_size=file_path.stat().st_size,
        )

        content = DocumentContent(full_text=full_text, sections=sections)

        elapsed = (time.time() - start_time) * 1000
        parsing_info = ParsingInfo(
            parser_used="markdown-it-py",
            fallback_used=False,
            warnings=warnings,
            processing_time_ms=round(elapsed, 2),
        )

        return ParseResult(content=content, metadata=metadata, parsing_info=parsing_info)
