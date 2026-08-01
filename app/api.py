from __future__ import annotations

import time
from datetime import UTC, datetime

from fastapi import FastAPI, HTTPException

from app.config import get_settings
from app.evaluation import evaluate_examples
from app.graph import run_graph
from app.ingestion import ingest_corpus
from app.schemas import AskRequest, AskResponse, EvaluateRequest, EvaluateResponse, IngestRequest, IngestResponse

settings = get_settings()
app = FastAPI(title=settings.project_title)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "project": settings.project_title, "domain": settings.domain}


@app.post("/ingest", response_model=IngestResponse)
def ingest(payload: IngestRequest) -> IngestResponse:
    docs_loaded, chunks_indexed = ingest_corpus(
        input_dir=payload.input_dir,
        reset_collection=payload.reset_collection,
    )
    return IngestResponse(
        docs_loaded=docs_loaded,
        chunks_indexed=chunks_indexed,
        collection_name=settings.collection_name,
    )


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    start = time.perf_counter()
    response = run_graph(payload.question)
    latency_ms = (time.perf_counter() - start) * 1000
    final_response = response.model_copy(update={"latency_ms": latency_ms})
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output_path = settings.log_dir / f"ask_{timestamp}.json"
    output_path.write_text(final_response.model_dump_json(indent=2), encoding="utf-8")
    return final_response


@app.post("/evaluate", response_model=EvaluateResponse)
def evaluate(payload: EvaluateRequest) -> EvaluateResponse:
    if not payload.examples:
        raise HTTPException(status_code=400, detail="At least one evaluation example is required.")
    return evaluate_examples(payload.examples)
