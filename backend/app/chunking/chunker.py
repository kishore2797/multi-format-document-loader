from __future__ import annotations

from app.models.document import Chunk, ChunkStrategy, DocumentContent
from app.chunking.strategies import fixed_size_chunks, semantic_chunks, sentence_chunks


STRATEGY_MAP = {
    ChunkStrategy.FIXED: fixed_size_chunks,
    ChunkStrategy.SEMANTIC: semantic_chunks,
    ChunkStrategy.SENTENCE: sentence_chunks,
}


def chunk_document(
    content: DocumentContent,
    strategy: ChunkStrategy = ChunkStrategy.SEMANTIC,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[Chunk]:
    """Chunk document content using the specified strategy."""
    if not content.full_text.strip():
        return []

    chunk_fn = STRATEGY_MAP.get(strategy, semantic_chunks)
    return chunk_fn(content, chunk_size=chunk_size, overlap=overlap)
