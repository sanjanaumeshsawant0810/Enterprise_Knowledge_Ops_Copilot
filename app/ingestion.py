from __future__ import annotations

from pathlib import Path

from knowledge_ops.index import build_seed_index, load_chunks

from app.schemas import ChunkRecord


def ingest_corpus(input_dir: str | None = None, reset_collection: bool = False) -> tuple[int, int]:
    # Transitional adapter: the canonical engine currently ingests the seed JSON corpus.
    # `input_dir` and `reset_collection` are accepted for backward compatibility only.
    manifest = build_seed_index()
    return manifest["document_count"], manifest["chunk_count"]


def load_saved_chunks() -> list[ChunkRecord]:
    return [
        ChunkRecord(
            chunk_id=chunk.chunk_id,
            source=chunk.source,
            section=f"chunk_{chunk.chunk_index + 1}",
            text=chunk.text,
            metadata=chunk.metadata,
        )
        for chunk in load_chunks()
    ]
