from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Document:
    doc_id: str
    title: str
    category: str
    source: str
    text: str


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    category: str
    source: str
    text: str
    chunk_index: int
    score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnswerResult:
    question: str
    answer: str
    citations: list[dict[str, Any]]
    unsupported: bool
    confidence: float
    retrieval_scores: list[float]
    trace: list[str]
    graph_enabled: bool = False


@dataclass
class CorpusManifest:
    corpus_id: str
    source_path: str
    source_files: list[str]
    document_count: int
    chunk_count: int
    chunk_size: int
    chunk_overlap: int
    created_at: str
    fingerprint: str
    document_ids: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
