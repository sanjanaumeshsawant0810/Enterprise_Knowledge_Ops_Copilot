from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - optional runtime dependency
    def load_dotenv() -> bool:
        return False


load_dotenv()


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
    openai_model: str = os.getenv("OPENAI_MODEL", "llama-3.3-70b-versatile")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    use_chroma: bool = os.getenv("USE_CHROMA", "false").lower() == "true"
    top_k: int = int(os.getenv("TOP_K", "5"))
    answer_min_score: float = float(os.getenv("ANSWER_MIN_SCORE", "0.18"))
    raw_corpus_path: Path = DATA_DIR / "raw" / "apertureops_support_docs.json"
    eval_path: Path = DATA_DIR / "eval" / "questions.jsonl"
    processed_dir: Path = DATA_DIR / "processed"
    analysis_dir: Path = DATA_DIR / "analysis"


def get_settings() -> Settings:
    return Settings()
