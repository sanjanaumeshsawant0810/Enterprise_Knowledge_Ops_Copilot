from __future__ import annotations

import csv
import time
from datetime import UTC, datetime

from app.config import get_settings
from app.graph import run_graph
from app.schemas import EvalExample, EvaluateResponse


def evaluate_examples(examples: list[EvalExample]) -> EvaluateResponse:
    settings = get_settings()
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output_path = settings.log_dir / f"evaluation_{timestamp}.csv"

    rows: list[dict[str, str | float | bool]] = []
    hits = 0
    unsupported_count = 0
    citation_hits = 0
    latencies: list[float] = []

    for example in examples:
        start = time.perf_counter()
        response = run_graph(example.question)
        latency_ms = (time.perf_counter() - start) * 1000
        latencies.append(latency_ms)
        answer_text = response.final_answer.lower()
        expected_text = example.expected_answer_summary.lower()
        match = expected_text[:80] in answer_text if expected_text else False
        citation_hit = example.expected_source in response.citations
        hits += int(match)
        citation_hits += int(citation_hit)
        unsupported_count += int(response.unsupported)
        rows.append(
            {
                "question": example.question,
                "question_type": example.question_type,
                "expected_source": example.expected_source,
                "answer": response.final_answer,
                "citations": "|".join(response.citations),
                "confidence": response.confidence,
                "unsupported": response.unsupported,
                "latency_ms": round(latency_ms, 2),
                "answer_match_proxy": match,
                "citation_hit": citation_hit,
            }
        )

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()) if rows else [])
        if rows:
            writer.writeheader()
            writer.writerows(rows)

    row_count = len(examples)
    avg_latency = sum(latencies) / row_count if row_count else 0.0
    return EvaluateResponse(
        rows_evaluated=row_count,
        accuracy_proxy=hits / row_count if row_count else 0.0,
        citation_hit_rate=citation_hits / row_count if row_count else 0.0,
        unsupported_rate=unsupported_count / row_count if row_count else 0.0,
        avg_latency_ms=avg_latency,
        output_csv=str(output_path),
    )
