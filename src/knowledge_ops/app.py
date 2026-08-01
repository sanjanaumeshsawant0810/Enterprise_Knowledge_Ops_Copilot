from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from .eval import evaluate
from .graph import run_graph
from .index import build_seed_index


app = FastAPI(title="Enterprise Knowledge Ops Copilot")


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ingest")
def ingest() -> dict[str, int]:
    return build_seed_index()


@app.post("/ask")
def ask_endpoint(payload: AskRequest) -> dict[str, object]:
    result = run_graph(payload.question)
    return {
        "question": result.question,
        "answer": result.answer,
        "citations": result.citations,
        "unsupported": result.unsupported,
        "confidence": result.confidence,
        "trace": result.trace,
        "graph_enabled": result.graph_enabled,
    }


@app.post("/evaluate")
def evaluate_endpoint() -> dict[str, object]:
    return evaluate()

