from __future__ import annotations

from knowledge_ops.index import load_chunks
from knowledge_ops.retrieval import HybridRetriever as CanonicalHybridRetriever

from app.schemas import ChunkRecord, RetrievedDocument


class ChromaStore:
    """Transitional compatibility stub.

    The canonical engine does not use Chroma in the current default path.
    This class remains only so older imports do not fail.
    """

    def reset_collection(self) -> None:
        return None

    def upsert(self, records: list[ChunkRecord]) -> None:
        return None


class BM25Retriever:
    def __init__(self, records: list[ChunkRecord]) -> None:
        self._retriever = CanonicalHybridRetriever(
            chunks=[
                _record_to_chunk(record)
                for record in records
            ]
        )

    def search(self, query: str, top_k: int) -> list[RetrievedDocument]:
        return _chunks_to_docs(self._retriever.search(query, top_k=top_k))


class HybridRetriever:
    def __init__(self, records: list[ChunkRecord]) -> None:
        self._retriever = CanonicalHybridRetriever(
            chunks=[_record_to_chunk(record) for record in records]
        )

    def retrieve(self, query: str, top_k: int) -> list[RetrievedDocument]:
        return _chunks_to_docs(self._retriever.search(query, top_k=top_k))


def estimate_context_quality(hits: list[RetrievedDocument]) -> float:
    if not hits:
        return 0.0
    return sum(max(hit.score, 0.0) for hit in hits[:3]) / min(len(hits), 3)


def _chunks_to_docs(chunks) -> list[RetrievedDocument]:
    return [
        RetrievedDocument(
            chunk_id=chunk.chunk_id,
            source=chunk.source,
            section=f"chunk_{chunk.chunk_index + 1}",
            text=chunk.text,
            score=chunk.score,
            retrieval_method="hybrid",
            metadata=chunk.metadata,
        )
        for chunk in chunks
    ]


def _record_to_chunk(record: ChunkRecord):
    from knowledge_ops.types import Chunk

    chunk_index = 0
    if record.section and record.section.startswith("chunk_"):
        try:
            chunk_index = max(int(record.section.split("_")[-1]) - 1, 0)
        except ValueError:
            chunk_index = 0
    return Chunk(
        chunk_id=record.chunk_id,
        doc_id=record.source,
        title=record.source,
        category="transitional",
        source=record.source,
        text=record.text,
        chunk_index=chunk_index,
        metadata=dict(record.metadata),
    )
