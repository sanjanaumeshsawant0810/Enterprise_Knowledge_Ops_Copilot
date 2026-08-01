from __future__ import annotations

from knowledge_ops.graph import run_graph as run_canonical_graph
from knowledge_ops.index import load_chunks
from knowledge_ops.retrieval import HybridRetriever

from app.schemas import AskResponse, RetrievedDocument


def _retrieve_docs(question: str) -> list[RetrievedDocument]:
    chunks = HybridRetriever(load_chunks()).search(question, top_k=5)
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


def run_graph(question: str) -> AskResponse:
    result = run_canonical_graph(question)
    return AskResponse(
        final_answer=result.answer,
        citations=[item["doc_id"] for item in result.citations],
        confidence=result.confidence,
        unsupported=result.unsupported,
        retrieved_docs=_retrieve_docs(question),
        graph_trace=result.trace,
        rewritten_question=None,
        latency_ms=0.0,
    )
