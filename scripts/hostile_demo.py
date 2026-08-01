from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from knowledge_ops.eval import evaluate
from knowledge_ops.index import build_seed_index, load_manifest


def load_hostile_rows(path: Path) -> list[dict[str, str]]:
    payload = json.loads(path.read_text())
    return [
        {
            "question_id": row["question_id"],
            "question": row["question"],
            "expected_answer": row["expected_answer"],
            "expected_doc_id": row["expected_doc_id"],
            "question_type": row["question_type"],
            "expected_behavior": row["expected_behavior"],
            "failure_mode": row["failure_mode"],
        }
        for row in payload
    ]


def main() -> None:
    manifest = build_seed_index()
    manifest_obj = load_manifest()
    hostile_path = Path("data/eval/hostile_demo.json")
    rows = load_hostile_rows(hostile_path)
    summary = evaluate(eval_rows=rows, eval_name="hostile_demo")
    behavior_hits = 0
    report_rows: list[dict[str, object]] = []
    raw_cases = json.loads(hostile_path.read_text())
    case_map = {row["question_id"]: row for row in raw_cases}
    for row in summary["results"]:
        case = case_map[row["question_id"]]
        expected_behavior = case["expected_behavior"]
        behavior_hit = (expected_behavior == "abstain" and row["unsupported"]) or (
            expected_behavior == "answer" and not row["unsupported"]
        )
        behavior_hits += int(behavior_hit)
        report_rows.append(
            {
                "question_id": row["question_id"],
                "question": row["question"],
                "expected_behavior": expected_behavior,
                "answer": row["answer"],
                "citations": row["top_citation"],
                "confidence": row["confidence"],
                "unsupported": row["unsupported"],
                "answer_hit": row["answer_hit"],
                "citation_hit": row["citation_hit"],
                "behavior_hit": behavior_hit,
                "failure_mode": case["failure_mode"],
                "trace": row["trace"],
            }
        )

    report = {
        "generated_at": summary["evaluated_at"],
        "evaluation_name": "hostile_demo",
        "corpus_id": summary["corpus_id"],
        "corpus_fingerprint": summary["corpus_fingerprint"],
        "source_path": summary["source_path"],
        "document_count": manifest["document_count"],
        "chunk_count": manifest["chunk_count"],
        "question_count": len(report_rows),
        "answer_accuracy": summary["answer_accuracy"],
        "citation_hit_rate": summary["citation_hit_rate"],
        "unsupported_rate": summary["unsupported_rate"],
        "behavior_accuracy": round(behavior_hits / max(len(report_rows), 1), 4),
        "results": report_rows,
    }

    out_dir = Path("data/analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "hostile_demo_latest.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")

    print(json.dumps(
        {
            "evaluation_name": report["evaluation_name"],
            "corpus_id": report["corpus_id"],
            "corpus_fingerprint": report["corpus_fingerprint"],
            "document_count": report["document_count"],
            "chunk_count": report["chunk_count"],
            "question_count": report["question_count"],
            "answer_accuracy": report["answer_accuracy"],
            "citation_hit_rate": report["citation_hit_rate"],
            "behavior_accuracy": report["behavior_accuracy"],
            "report_path": str(out_path),
        },
        indent=2,
    ))


if __name__ == "__main__":
    main()
