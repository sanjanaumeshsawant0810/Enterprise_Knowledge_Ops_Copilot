from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from knowledge_ops.graph import run_graph


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        raise SystemExit("Usage: python scripts/ask.py 'your question here'")
    result = run_graph(question)
    print(
        json.dumps(
            {
                "question": result.question,
                "answer": result.answer,
                "unsupported": result.unsupported,
                "confidence": result.confidence,
                "citations": result.citations,
                "trace": result.trace,
                "graph_enabled": result.graph_enabled,
            },
            indent=2,
        )
    )
