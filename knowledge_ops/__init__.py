from __future__ import annotations

from pathlib import Path

# Make the src-layout package importable from the repo root so
# `python`, `streamlit`, and `uvicorn` work without requiring `pip install -e .`.
__path__ = [str(Path(__file__).resolve().parent.parent / "src" / "knowledge_ops")]
