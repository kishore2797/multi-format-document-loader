from __future__ import annotations

import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse, JSONResponse

from app.models.document import DocumentResponse, DocumentStatus
from app.models.schemas import (
    BatchStatusResponse,
    DocumentListResponse,
    RetryRequest,
)
from app.services.pipeline import retry_document
from app.services.storage import document_store

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """List all documents with optional status filter."""
    all_docs = document_store.get_all()

    if status:
        all_docs = [d for d in all_docs if d.status.value == status]

    # Sort by created_at descending
    all_docs.sort(key=lambda d: d.created_at, reverse=True)

    total = len(all_docs)
    docs = all_docs[offset: offset + limit]

    return DocumentListResponse(
        total=total,
        documents=[d.to_response() for d in docs],
    )


@router.delete("/batch/delete")
async def delete_batch(document_ids: list[str]):
    """Delete multiple documents."""
    count = document_store.delete_batch(document_ids)
    return {"message": f"Deleted {count} documents", "deleted_count": count}


@router.get("/batch/{batch_id}/status", response_model=BatchStatusResponse)
async def get_batch_status(batch_id: str):
    """Get status of a batch upload."""
    docs = document_store.get_batch_documents(batch_id)
    if not docs:
        raise HTTPException(status_code=404, detail="Batch not found")

    completed = sum(1 for d in docs if d.status == DocumentStatus.READY)
    failed = sum(1 for d in docs if d.status == DocumentStatus.FAILED)
    in_progress = len(docs) - completed - failed

    return BatchStatusResponse(
        batch_id=batch_id,
        total_files=len(docs),
        completed=completed,
        failed=failed,
        in_progress=in_progress,
        documents=[d.to_response() for d in docs],
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get a single document by ID."""
    record = document_store.get(document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return record.to_response()


@router.get("/{document_id}/status")
async def get_document_status(document_id: str):
    """Get processing status of a document."""
    record = document_store.get(document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")

    response = {
        "document_id": document_id,
        "status": record.status.value,
        "filename": record.original_filename,
    }

    if record.status == DocumentStatus.FAILED:
        response["error"] = record.error
        response["error_type"] = record.error_type.value if record.error_type else None
        response["suggested_action"] = _suggest_action(record.error_type)

    if record.status == DocumentStatus.READY:
        response["chunk_count"] = len(record.chunks)
        response["word_count"] = record.metadata.word_count

    return response


@router.get("/{document_id}/export")
async def export_document(
    document_id: str,
    format: str = Query("json", description="Export format: json, text, jsonl"),
):
    """Export parsed document content in various formats."""
    record = document_store.get(document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")

    if record.status != DocumentStatus.READY:
        raise HTTPException(status_code=400, detail=f"Document not ready. Status: {record.status.value}")

    if format == "text":
        return PlainTextResponse(
            content=record.content.full_text if record.content else "",
            media_type="text/plain",
        )

    elif format == "jsonl":
        lines = []
        for chunk in record.chunks:
            lines.append(json.dumps(chunk.model_dump()))
        return PlainTextResponse(
            content="\n".join(lines),
            media_type="application/jsonl",
        )

    elif format == "csv":
        if not record.content or not record.content.sections:
            raise HTTPException(status_code=400, detail="No tabular data available for CSV export")

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["section_heading", "level", "type", "text"])
        for section in record.content.sections:
            writer.writerow([section.heading or "", section.level, section.section_type or "", section.text])
        return PlainTextResponse(
            content=output.getvalue(),
            media_type="text/csv",
        )

    else:  # json
        return record.to_response()


@router.post("/{document_id}/retry", response_model=DocumentResponse)
async def retry_document_endpoint(document_id: str, body: RetryRequest = None):
    """Retry parsing a failed document."""
    record = document_store.get(document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")

    if body is None:
        body = RetryRequest()

    result = retry_document(
        document_id=document_id,
        force_parser=body.force_parser,
        force_encoding=body.force_encoding,
        chunking=body.chunking,
    )

    if result is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return result.to_response()


@router.delete("/{document_id}")
async def delete_document(document_id: str, permanent: bool = Query(False)):
    """Delete a document."""
    success = document_store.delete(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted", "document_id": document_id}


def _suggest_action(error_type) -> str:
    if error_type is None:
        return "Try re-uploading the file"
    suggestions = {
        "CORRUPT_FILE": "The file appears corrupted. Try re-saving it and uploading again.",
        "PASSWORD_PROTECTED": "Remove the password protection and re-upload.",
        "EMPTY_FILE": "The file is empty. Check the file and re-upload.",
        "UNSUPPORTED_FORMAT": "This format is not supported. Use PDF, DOCX, TXT, or MD.",
        "PARSE_ERROR": "Try retrying with a different parser or settings.",
        "ENCODING_ERROR": "Try specifying the encoding manually via retry.",
    }
    return suggestions.get(error_type.value if hasattr(error_type, "value") else str(error_type), "Try re-uploading")
