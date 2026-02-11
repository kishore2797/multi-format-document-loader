from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Optional

from app.config import UPLOAD_DIR
from app.models.document import DocumentRecord


class DocumentStore:
    """In-memory document store backed by filesystem for file storage."""

    def __init__(self):
        self._documents: dict[str, DocumentRecord] = {}
        self._batches: dict[str, list[str]] = {}  # batch_id -> [doc_ids]

    def save(self, record: DocumentRecord) -> None:
        self._documents[record.document_id] = record

    def get(self, document_id: str) -> Optional[DocumentRecord]:
        return self._documents.get(document_id)

    def get_all(self) -> list[DocumentRecord]:
        return list(self._documents.values())

    def delete(self, document_id: str) -> bool:
        record = self._documents.pop(document_id, None)
        if record is None:
            return False
        # Remove file from disk
        file_path = Path(record.file_path)
        if file_path.exists():
            file_path.unlink()
        return True

    def delete_batch(self, document_ids: list[str]) -> int:
        count = 0
        for doc_id in document_ids:
            if self.delete(doc_id):
                count += 1
        return count

    def register_batch(self, batch_id: str, document_ids: list[str]) -> None:
        self._batches[batch_id] = document_ids

    def get_batch(self, batch_id: str) -> Optional[list[str]]:
        return self._batches.get(batch_id)

    def get_batch_documents(self, batch_id: str) -> list[DocumentRecord]:
        doc_ids = self._batches.get(batch_id, [])
        return [self._documents[did] for did in doc_ids if did in self._documents]

    def save_uploaded_file(self, document_id: str, filename: str, content: bytes) -> Path:
        """Save uploaded file to disk and return the path."""
        doc_dir = UPLOAD_DIR / document_id
        doc_dir.mkdir(parents=True, exist_ok=True)
        file_path = doc_dir / filename
        file_path.write_bytes(content)
        return file_path


# Global store instance
document_store = DocumentStore()
