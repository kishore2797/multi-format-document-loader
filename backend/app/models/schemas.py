from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from app.models.document import ChunkStrategy, DocumentResponse


class PDFSettings(BaseModel):
    extract_tables: bool = True
    exclude_headers_footers: bool = False
    fallback_parser: str = "unstructured"


class DOCXSettings(BaseModel):
    preserve_styles: bool = True
    extract_images: bool = False


class ChunkingSettings(BaseModel):
    strategy: ChunkStrategy = ChunkStrategy.SEMANTIC
    chunk_size: int = 1000
    overlap: int = 200


class UploadSettings(BaseModel):
    pdf_settings: PDFSettings = Field(default_factory=PDFSettings)
    docx_settings: DOCXSettings = Field(default_factory=DOCXSettings)
    chunking: ChunkingSettings = Field(default_factory=ChunkingSettings)


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str


class BatchUploadResponse(BaseModel):
    batch_id: str
    total_files: int
    accepted: int
    rejected: int
    files: list[UploadResponse]


class BatchStatusResponse(BaseModel):
    batch_id: str
    total_files: int
    completed: int
    failed: int
    in_progress: int
    documents: list[DocumentResponse]


class RetryRequest(BaseModel):
    force_parser: Optional[str] = None
    force_encoding: Optional[str] = None
    chunking: Optional[ChunkingSettings] = None


class ExportFormat(BaseModel):
    format: str = "json"  # json, text, csv, jsonl


class DocumentListResponse(BaseModel):
    total: int
    documents: list[DocumentResponse]


class HealthResponse(BaseModel):
    status: str
    parsers: dict[str, dict]
    supported_formats: list[str]


class DiagnosticsResponse(BaseModel):
    status: str
    parsers: dict[str, dict]
    benchmarks: dict[str, float]


class ErrorResponse(BaseModel):
    error: str
    error_type: Optional[str] = None
    detail: Optional[str] = None
