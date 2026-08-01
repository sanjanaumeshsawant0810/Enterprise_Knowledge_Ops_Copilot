from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from knowledge_ops.eval import evaluate


if __name__ == "__main__":
    summary = evaluate()
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2))
