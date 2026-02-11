from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile, HTTPException

from app.config import MAX_FILE_SIZE, MAX_BATCH_FILES, SUPPORTED_EXTENSIONS
from app.models.schemas import (
    BatchUploadResponse,
    ChunkingSettings,
    UploadResponse,
    UploadSettings,
)
from app.services.pipeline import process_document
from app.services.storage import document_store

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    chunk_strategy: str = Form("semantic"),
    chunk_size: int = Form(1000),
    chunk_overlap: int = Form(200),
):
    """Upload a single document for parsing."""
    # Validate extension
    filename = file.filename or "unknown"
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{ext}'. Supported: {', '.join(SUPPORTED_EXTENSIONS)}",
        )

    # Read file content
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB",
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    # Build settings from form params
    from app.models.document import ChunkStrategy as CS
    strategy_map = {"fixed": CS.FIXED, "semantic": CS.SEMANTIC, "sentence": CS.SENTENCE}
    settings = UploadSettings(
        chunking=ChunkingSettings(
            strategy=strategy_map.get(chunk_strategy, CS.SEMANTIC),
            chunk_size=chunk_size,
            overlap=chunk_overlap,
        )
    )

    record = process_document(content, filename, settings=settings)

    return UploadResponse(
        document_id=record.document_id,
        filename=record.original_filename,
        status=record.status.value,
        message="Document processed successfully" if record.status == "ready" else (record.error or "Processing"),
    )


@router.post("/batch", response_model=BatchUploadResponse)
async def upload_batch(
    files: list[UploadFile] = File(...),
    chunk_strategy: str = Form("semantic"),
    chunk_size: int = Form(1000),
    chunk_overlap: int = Form(200),
):
    """Upload multiple documents in a single batch."""
    if len(files) > MAX_BATCH_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Too many files. Maximum: {MAX_BATCH_FILES} per batch",
        )

    from app.models.document import ChunkStrategy as CS
    strategy_map = {"fixed": CS.FIXED, "semantic": CS.SEMANTIC, "sentence": CS.SENTENCE}
    settings = UploadSettings(
        chunking=ChunkingSettings(
            strategy=strategy_map.get(chunk_strategy, CS.SEMANTIC),
            chunk_size=chunk_size,
            overlap=chunk_overlap,
        )
    )

    batch_id = str(uuid.uuid4())
    results: list[UploadResponse] = []
    doc_ids: list[str] = []
    accepted = 0
    rejected = 0

    for file in files:
        filename = file.filename or "unknown"
        ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if ext not in SUPPORTED_EXTENSIONS:
            results.append(UploadResponse(
                document_id="",
                filename=filename,
                status="rejected",
                message=f"Unsupported format: {ext}",
            ))
            rejected += 1
            continue

        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            results.append(UploadResponse(
                document_id="",
                filename=filename,
                status="rejected",
                message="File too large",
            ))
            rejected += 1
            continue

        record = process_document(content, filename, settings=settings, batch_id=batch_id)
        doc_ids.append(record.document_id)

        status = "accepted" if record.status.value == "ready" else record.status.value
        results.append(UploadResponse(
            document_id=record.document_id,
            filename=filename,
            status=status,
            message="Processed" if record.status.value == "ready" else (record.error or "Processing"),
        ))
        accepted += 1

    document_store.register_batch(batch_id, doc_ids)

    return BatchUploadResponse(
        batch_id=batch_id,
        total_files=len(files),
        accepted=accepted,
        rejected=rejected,
        files=results,
    )
