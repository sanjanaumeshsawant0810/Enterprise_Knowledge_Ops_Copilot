from __future__ import annotations

import csv
import json
from datetime import datetime, timezone

from .config import get_settings
from .graph import run_graph
from .index import load_manifest


def load_eval_rows() -> list[dict[str, str]]:
    settings = get_settings()
    rows: list[dict[str, str]] = []
    for line in settings.eval_path.read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def evaluate(eval_rows: list[dict[str, str]] | None = None, eval_name: str | None = None) -> dict[str, object]:
    settings = get_settings()
    settings.analysis_dir.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    rows = eval_rows or load_eval_rows()
    results: list[dict[str, object]] = []
    answer_hits = 0
    citation_hits = 0
    unsupported_count = 0
    for row in rows:
        result = run_graph(row["question"])
        answer_hit = row["expected_answer"].lower() in result.answer.lower()
        citation_doc_ids = [item["doc_id"] for item in result.citations]
        citation_hit = row["expected_doc_id"] in citation_doc_ids
        answer_hits += int(answer_hit)
        citation_hits += int(citation_hit)
        unsupported_count += int(result.unsupported)
        results.append(
            {
                **row,
                "answer": result.answer,
                "unsupported": result.unsupported,
                "confidence": result.confidence,
                "answer_hit": answer_hit,
                "citation_hit": citation_hit,
                "top_citation": citation_doc_ids[0] if citation_doc_ids else "",
                "trace": " > ".join(result.trace),
            }
        )
    summary = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "evaluation_name": eval_name or settings.eval_path.stem,
        "corpus_id": manifest.corpus_id,
        "corpus_fingerprint": manifest.fingerprint,
        "source_path": manifest.source_path,
        "question_count": len(rows),
        "strategy": "rag",
        "model": settings.openai_model or "extractive_fallback",
        "top_k": settings.top_k,
        "answer_accuracy": round(answer_hits / max(len(rows), 1), 4),
        "citation_hit_rate": round(citation_hits / max(len(rows), 1), 4),
        "unsupported_rate": round(unsupported_count / max(len(rows), 1), 4),
        "results": results,
    }
    write_eval_outputs(summary)
    return summary


def write_eval_outputs(summary: dict[str, object]) -> None:
    settings = get_settings()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = settings.analysis_dir / "latest_eval.json"
    csv_path = settings.analysis_dir / "latest_eval.csv"
    stamped_json = settings.analysis_dir / f"eval_{timestamp}.json"
    stamped_csv = settings.analysis_dir / f"eval_{timestamp}.csv"
    payload = json.dumps(summary, indent=2)
    json_path.write_text(payload)
    stamped_json.write_text(payload)
    base_fieldnames = [
        "corpus_id",
        "corpus_fingerprint",
        "question_id",
        "question",
        "expected_answer",
        "expected_doc_id",
        "question_type",
        "answer",
        "unsupported",
        "confidence",
        "answer_hit",
        "citation_hit",
        "top_citation",
        "trace",
    ]
    extra_fields: list[str] = []
    for row in summary["results"]:
        for key in row.keys():
            if key not in base_fieldnames and key not in extra_fields:
                extra_fields.append(key)
    fieldnames = base_fieldnames + extra_fields
    for target in [csv_path, stamped_csv]:
        with target.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for row in summary["results"]:
                writer.writerow(
                    {
                        "corpus_id": summary["corpus_id"],
                        "corpus_fingerprint": summary["corpus_fingerprint"],
                        **row,
                    }
                )
