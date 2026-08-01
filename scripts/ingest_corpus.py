from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from knowledge_ops.index import build_seed_index


if __name__ == "__main__":
    manifest = build_seed_index()
    print(manifest)
