from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    project_title: str = "Enterprise Knowledge Ops Copilot"
    subtitle: str = (
        "An agentic RAG system built with LangGraph for grounded enterprise "
        "document search and question answering"
    )
    domain: str = "customer support docs"
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    rerank_model: str = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
    chroma_dir: Path = Path(os.getenv("CHROMA_DIR", "data/processed/chroma"))
    chunk_record_path: Path = Path(os.getenv("CHUNK_RECORD_PATH", "data/processed/chunks.jsonl"))
    corpus_dir: Path = Path("data/corpus")
    eval_dir: Path = Path("data/evals")
    log_dir: Path = Path(os.getenv("LOG_DIR", "logs"))
    api_host: str = os.getenv("API_HOST", "127.0.0.1")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    collection_name: str = "enterprise_knowledge_ops"
    chunk_size: int = 900
    chunk_overlap: int = 150
    retrieve_top_k: int = 8
    rerank_top_k: int = 5
    grounding_min_sources: int = 1
    weak_context_threshold: float = 0.45

    def ensure_paths(self) -> None:
        self.corpus_dir.mkdir(parents=True, exist_ok=True)
        self.eval_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.chunk_record_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_paths()
    return settings
