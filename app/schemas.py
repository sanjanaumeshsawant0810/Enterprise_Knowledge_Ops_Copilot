from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ChunkRecord(BaseModel):
    chunk_id: str
    source: str
    section: str | None = None
    text: str
    metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)


class RetrievedDocument(BaseModel):
    chunk_id: str
    source: str
    section: str | None = None
    text: str
    score: float
    retrieval_method: str
    metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)


class AskRequest(BaseModel):
    question: str
    top_k: int = 8
    force_rewrite: bool = False


class AskResponse(BaseModel):
    final_answer: str
    citations: list[str]
    confidence: float
    unsupported: bool
    retrieved_docs: list[RetrievedDocument]
    graph_trace: list[str]
    rewritten_question: str | None = None
    latency_ms: float


class IngestRequest(BaseModel):
    input_dir: str | None = None
    reset_collection: bool = False


class IngestResponse(BaseModel):
    docs_loaded: int
    chunks_indexed: int
    collection_name: str


class EvalExample(BaseModel):
    question: str
    expected_answer_summary: str
    expected_source: str
    question_type: Literal["factoid", "process", "policy", "troubleshooting", "comparison"]


class EvaluateRequest(BaseModel):
    examples: list[EvalExample]


class EvaluateResponse(BaseModel):
    rows_evaluated: int
    accuracy_proxy: float
    citation_hit_rate: float
    unsupported_rate: float
    avg_latency_ms: float
    output_csv: str

