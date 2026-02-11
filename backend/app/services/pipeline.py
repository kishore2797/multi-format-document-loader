from __future__ import annotations

import uuid
from pathlib import Path

from app.chunking.chunker import chunk_document
from app.models.document import (
    ChunkStrategy,
    DocumentContent,
    DocumentFormat,
    DocumentRecord,
    DocumentStatus,
    ErrorType,
)
from app.models.schemas import ChunkingSettings, UploadSettings
from app.parsers.registry import default_registry
from app.services.storage import document_store


EXTENSION_TO_FORMAT = {
    ".pdf": DocumentFormat.PDF,
    ".docx": DocumentFormat.DOCX,
    ".txt": DocumentFormat.TXT,
    ".md": DocumentFormat.MARKDOWN,
}


def get_format_from_extension(ext: str) -> DocumentFormat | None:
    return EXTENSION_TO_FORMAT.get(ext.lower())


def process_document(
    file_content: bytes,
    original_filename: str,
    settings: UploadSettings | None = None,
    batch_id: str | None = None,
) -> DocumentRecord:
    """Full pipeline: save → validate → parse → chunk → store."""
    if settings is None:
        settings = UploadSettings()

    doc_id = str(uuid.uuid4())
    ext = Path(original_filename).suffix.lower()
    fmt = get_format_from_extension(ext)

    # Create initial record
    record = DocumentRecord(
        document_id=doc_id,
        filename=f"{doc_id}{ext}",
        original_filename=original_filename,
        format=fmt or DocumentFormat.TXT,
        status=DocumentStatus.UPLOADED,
        batch_id=batch_id,
    )

    # Check format support
    if fmt is None:
        record.status = DocumentStatus.FAILED
        record.error = f"Unsupported file extension: {ext}"
        record.error_type = ErrorType.UNSUPPORTED_FORMAT
        document_store.save(record)
        return record

    # Save file to disk
    file_path = document_store.save_uploaded_file(doc_id, record.filename, file_content)
    record.file_path = str(file_path)

    # Check for empty file
    if len(file_content) == 0:
        record.status = DocumentStatus.FAILED
        record.error = "File is empty"
        record.error_type = ErrorType.EMPTY_FILE
        document_store.save(record)
        return record

    # Validate
    record.status = DocumentStatus.VALIDATING
    document_store.save(record)

    parser = default_registry.get_parser(file_path)
    if parser is None:
        record.status = DocumentStatus.FAILED
        record.error = f"No parser registered for {ext}"
        record.error_type = ErrorType.UNSUPPORTED_FORMAT
        document_store.save(record)
        return record

    is_valid, validation_error = parser.validate(file_path)
    if not is_valid:
        record.status = DocumentStatus.FAILED
        record.error = validation_error or "Validation failed"
        # Map known error strings to ErrorType
        if validation_error == "PASSWORD_PROTECTED":
            record.error_type = ErrorType.PASSWORD_PROTECTED
        elif validation_error == "CORRUPT_FILE":
            record.error_type = ErrorType.CORRUPT_FILE
        elif validation_error == "ENCODING_ERROR":
            record.error_type = ErrorType.ENCODING_ERROR
        else:
            record.error_type = ErrorType.PARSE_ERROR
        document_store.save(record)
        return record

    # Parse
    record.status = DocumentStatus.PARSING
    document_store.save(record)

    try:
        parse_kwargs = {}
        if fmt == DocumentFormat.TXT:
            pass  # Could add force_encoding from settings
        elif fmt == DocumentFormat.DOCX:
            parse_kwargs["preserve_styles"] = settings.docx_settings.preserve_styles

        result = parser.parse(file_path, **parse_kwargs)
        record.content = result.content
        record.metadata = result.metadata
        record.parsing = result.parsing_info
    except Exception as e:
        record.status = DocumentStatus.FAILED
        record.error = f"Parse error: {str(e)}"
        record.error_type = ErrorType.PARSE_ERROR
        document_store.save(record)
        return record

    # Chunk
    record.status = DocumentStatus.CHUNKING
    document_store.save(record)

    try:
        chunks = chunk_document(
            content=record.content,
            strategy=settings.chunking.strategy,
            chunk_size=settings.chunking.chunk_size,
            overlap=settings.chunking.overlap,
        )
        record.chunks = chunks
    except Exception as e:
        record.status = DocumentStatus.FAILED
        record.error = f"Chunking error: {str(e)}"
        record.error_type = ErrorType.PARSE_ERROR
        document_store.save(record)
        return record

    # Done
    record.status = DocumentStatus.READY
    document_store.save(record)
    return record


def retry_document(
    document_id: str,
    force_parser: str | None = None,
    force_encoding: str | None = None,
    chunking: ChunkingSettings | None = None,
) -> DocumentRecord | None:
    """Retry parsing a failed document."""
    record = document_store.get(document_id)
    if record is None:
        return None

    if record.retry_count >= 3:
        record.error = "Maximum retries (3) exceeded"
        document_store.save(record)
        return record

    record.retry_count += 1
    record.error = None
    record.error_type = None

    file_path = Path(record.file_path)
    if not file_path.exists():
        record.status = DocumentStatus.FAILED
        record.error = "Original file no longer exists. Please re-upload."
        record.error_type = ErrorType.PARSE_ERROR
        document_store.save(record)
        return record

    # Get parser
    if force_parser:
        parser = default_registry.get_parser_by_extension(f".{force_parser}")
    else:
        parser = default_registry.get_parser(file_path)

    if parser is None:
        record.status = DocumentStatus.FAILED
        record.error = "No suitable parser found"
        record.error_type = ErrorType.UNSUPPORTED_FORMAT
        document_store.save(record)
        return record

    # Validate
    record.status = DocumentStatus.VALIDATING
    document_store.save(record)

    is_valid, validation_error = parser.validate(file_path)
    if not is_valid:
        record.status = DocumentStatus.FAILED
        record.error = validation_error
        document_store.save(record)
        return record

    # Parse
    record.status = DocumentStatus.PARSING
    document_store.save(record)

    try:
        parse_kwargs = {}
        if force_encoding:
            parse_kwargs["force_encoding"] = force_encoding
        result = parser.parse(file_path, **parse_kwargs)
        record.content = result.content
        record.metadata = result.metadata
        record.parsing = result.parsing_info
    except Exception as e:
        record.status = DocumentStatus.FAILED
        record.error = f"Parse error: {str(e)}"
        record.error_type = ErrorType.PARSE_ERROR
        document_store.save(record)
        return record

    # Chunk
    record.status = DocumentStatus.CHUNKING
    document_store.save(record)

    chunk_settings = chunking or ChunkingSettings()
    try:
        chunks = chunk_document(
            content=record.content,
            strategy=chunk_settings.strategy,
            chunk_size=chunk_settings.chunk_size,
            overlap=chunk_settings.overlap,
        )
        record.chunks = chunks
    except Exception as e:
        record.status = DocumentStatus.FAILED
        record.error = f"Chunking error: {str(e)}"
        document_store.save(record)
        return record

    record.status = DocumentStatus.READY
    document_store.save(record)
    return record
