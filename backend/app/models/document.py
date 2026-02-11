from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    VALIDATING = "validating"
    PARSING = "parsing"
    CHUNKING = "chunking"
    READY = "ready"
    FAILED = "failed"


class DocumentFormat(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MARKDOWN = "md"


class ChunkStrategy(str, Enum):
    FIXED = "fixed"
    SEMANTIC = "semantic"
    SENTENCE = "sentence"


class ErrorType(str, Enum):
    CORRUPT_FILE = "CORRUPT_FILE"
    PASSWORD_PROTECTED = "PASSWORD_PROTECTED"
    EMPTY_FILE = "EMPTY_FILE"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    PARSE_ERROR = "PARSE_ERROR"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    ENCODING_ERROR = "ENCODING_ERROR"


class DocumentMetadata(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    created_date: Optional[str] = None
    modified_date: Optional[str] = None
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    char_count: Optional[int] = None
    line_count: Optional[int] = None
    file_size: int = 0
    encoding: Optional[str] = None


class Section(BaseModel):
    heading: Optional[str] = None
    level: int = 0
    text: str = ""
    section_type: Optional[str] = None


class DocumentContent(BaseModel):
    full_text: str = ""
    sections: list[Section] = Field(default_factory=list)


class Chunk(BaseModel):
    chunk_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    chunk_index: int = 0
    text: str = ""
    char_count: int = 0
    token_count_estimate: int = 0
    page_number: Optional[int] = None
    section_heading: Optional[str] = None
    position_in_document: float = 0.0


class ParsingInfo(BaseModel):
    parser_used: str = ""
    fallback_used: bool = False
    warnings: list[str] = Field(default_factory=list)
    processing_time_ms: float = 0.0


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    format: DocumentFormat
    status: DocumentStatus
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    content: Optional[DocumentContent] = None
    chunks: list[Chunk] = Field(default_factory=list)
    parsing: Optional[ParsingInfo] = None
    error: Optional[str] = None
    error_type: Optional[ErrorType] = None
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    retry_count: int = 0


class DocumentRecord(BaseModel):
    """Internal storage record for a document."""
    document_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    original_filename: str
    format: DocumentFormat
    status: DocumentStatus = DocumentStatus.UPLOADED
    file_path: str = ""
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    content: Optional[DocumentContent] = None
    chunks: list[Chunk] = Field(default_factory=list)
    parsing: Optional[ParsingInfo] = None
    error: Optional[str] = None
    error_type: Optional[ErrorType] = None
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    retry_count: int = 0
    batch_id: Optional[str] = None

    def to_response(self) -> DocumentResponse:
        return DocumentResponse(
            document_id=self.document_id,
            filename=self.original_filename,
            format=self.format,
            status=self.status,
            metadata=self.metadata,
            content=self.content,
            chunks=self.chunks,
            parsing=self.parsing,
            error=self.error,
            error_type=self.error_type,
            created_at=self.created_at,
            retry_count=self.retry_count,
        )
