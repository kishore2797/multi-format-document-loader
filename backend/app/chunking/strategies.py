from __future__ import annotations

import re
import uuid
from typing import Optional

from app.models.document import Chunk, DocumentContent, Section


def _estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token for English."""
    return max(1, len(text) // 4)


def fixed_size_chunks(
    content: DocumentContent,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[Chunk]:
    """Split text into fixed-size character chunks with overlap."""
    text = content.full_text
    if not text:
        return []

    chunks: list[Chunk] = []
    start = 0
    idx = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunk_text = text[start:end]

        # Find the section heading for this position
        section_heading = _find_section_at_position(content.sections, start, text)

        chunks.append(
            Chunk(
                chunk_id=str(uuid.uuid4()),
                chunk_index=idx,
                text=chunk_text,
                char_count=len(chunk_text),
                token_count_estimate=_estimate_tokens(chunk_text),
                section_heading=section_heading,
                position_in_document=round(start / text_len, 4) if text_len > 0 else 0,
            )
        )

        idx += 1
        start = end - overlap if end < text_len else text_len

    return chunks


def semantic_chunks(
    content: DocumentContent,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[Chunk]:
    """Split text by document sections/headings. Falls back to fixed if no sections."""
    sections = content.sections
    if not sections or len(sections) <= 1:
        return fixed_size_chunks(content, chunk_size, overlap)

    chunks: list[Chunk] = []
    idx = 0
    text_len = len(content.full_text) or 1

    for section in sections:
        section_text = section.text.strip()
        if not section_text:
            continue

        # If section is larger than chunk_size, sub-chunk it
        if len(section_text) > chunk_size:
            sub_start = 0
            while sub_start < len(section_text):
                sub_end = min(sub_start + chunk_size, len(section_text))
                sub_text = section_text[sub_start:sub_end]

                # Find position in full document
                pos = content.full_text.find(sub_text[:50])
                position = round(pos / text_len, 4) if pos >= 0 else 0

                chunks.append(
                    Chunk(
                        chunk_id=str(uuid.uuid4()),
                        chunk_index=idx,
                        text=sub_text,
                        char_count=len(sub_text),
                        token_count_estimate=_estimate_tokens(sub_text),
                        section_heading=section.heading,
                        position_in_document=position,
                    )
                )
                idx += 1
                sub_start = sub_end - overlap if sub_end < len(section_text) else len(section_text)
        else:
            pos = content.full_text.find(section_text[:50])
            position = round(pos / text_len, 4) if pos >= 0 else 0

            chunks.append(
                Chunk(
                    chunk_id=str(uuid.uuid4()),
                    chunk_index=idx,
                    text=section_text,
                    char_count=len(section_text),
                    token_count_estimate=_estimate_tokens(section_text),
                    section_heading=section.heading,
                    position_in_document=position,
                )
            )
            idx += 1

    return chunks


def sentence_chunks(
    content: DocumentContent,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[Chunk]:
    """Split text on sentence boundaries, no mid-sentence cuts."""
    text = content.full_text
    if not text:
        return []

    # Split into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if not sentences:
        return fixed_size_chunks(content, chunk_size, overlap)

    chunks: list[Chunk] = []
    idx = 0
    current_chunk: list[str] = []
    current_len = 0
    text_len = len(text) or 1
    char_offset = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if current_len + len(sentence) > chunk_size and current_chunk:
            # Emit current chunk
            chunk_text = " ".join(current_chunk)
            section_heading = _find_section_at_position(content.sections, char_offset, text)

            chunks.append(
                Chunk(
                    chunk_id=str(uuid.uuid4()),
                    chunk_index=idx,
                    text=chunk_text,
                    char_count=len(chunk_text),
                    token_count_estimate=_estimate_tokens(chunk_text),
                    section_heading=section_heading,
                    position_in_document=round(char_offset / text_len, 4),
                )
            )
            idx += 1

            # Overlap: keep last few sentences that fit within overlap size
            overlap_sentences: list[str] = []
            overlap_len = 0
            for s in reversed(current_chunk):
                if overlap_len + len(s) > overlap:
                    break
                overlap_sentences.insert(0, s)
                overlap_len += len(s) + 1

            char_offset += current_len - overlap_len
            current_chunk = overlap_sentences
            current_len = overlap_len

        current_chunk.append(sentence)
        current_len += len(sentence) + 1

    # Emit remaining
    if current_chunk:
        chunk_text = " ".join(current_chunk)
        section_heading = _find_section_at_position(content.sections, char_offset, text)
        chunks.append(
            Chunk(
                chunk_id=str(uuid.uuid4()),
                chunk_index=idx,
                text=chunk_text,
                char_count=len(chunk_text),
                token_count_estimate=_estimate_tokens(chunk_text),
                section_heading=section_heading,
                position_in_document=round(char_offset / text_len, 4),
            )
        )

    return chunks


def _find_section_at_position(
    sections: list[Section], char_offset: int, full_text: str
) -> Optional[str]:
    """Find which section heading corresponds to a character offset."""
    if not sections:
        return None

    last_heading: Optional[str] = None
    running_offset = 0

    for section in sections:
        section_start = full_text.find(section.text[:30], running_offset) if section.text else -1
        if section_start >= 0:
            if section_start > char_offset:
                break
            last_heading = section.heading
            running_offset = section_start

    return last_heading
