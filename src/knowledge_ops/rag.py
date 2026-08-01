from __future__ import annotations

import re

from .config import get_settings
from .llm import generate_answer
from .retrieval import HybridRetriever
from .types import AnswerResult, Chunk


def ask(question: str, retriever: HybridRetriever | None = None, trace_prefix: list[str] | None = None) -> AnswerResult:
    settings = get_settings()
    trace = list(trace_prefix or [])
    active_retriever = retriever or HybridRetriever()
    trace.append("retrieve_documents")
    chunks = active_retriever.search(question, top_k=settings.top_k)
    confidence = chunks[0].score if chunks else 0.0
    if confidence < settings.answer_min_score:
        trace.append("fallback_unsupported")
        return AnswerResult(
            question=question,
            answer="UNSUPPORTED: the retrieved context was too weak to answer reliably.",
            citations=[],
            unsupported=True,
            confidence=confidence,
            retrieval_scores=[chunk.score for chunk in chunks],
            trace=trace,
        )
    trace.append("generate_answer")
    answer = generate_answer(question, chunks)
    unsupported = "UNSUPPORTED" in answer.upper()
    if unsupported:
        trace.append("llm_marked_unsupported")
    citations = build_citations(chunks)
    return AnswerResult(
        question=question,
        answer=clean_answer(answer),
        citations=citations,
        unsupported=unsupported,
        confidence=confidence,
        retrieval_scores=[chunk.score for chunk in chunks],
        trace=trace,
    )


def build_citations(chunks: list[Chunk]) -> list[dict[str, str | int | float]]:
    citations: list[dict[str, str | int | float]] = []
    for chunk in chunks:
        citations.append(
            {
                "doc_id": chunk.doc_id,
                "title": chunk.title,
                "source": chunk.source,
                "chunk_index": chunk.chunk_index,
                "score": round(chunk.score, 4),
            }
        )
    return citations


def clean_answer(answer: str) -> str:
    return re.sub(r"\s+", " ", answer).strip()

