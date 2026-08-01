from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import get_settings
from .corpus import load_documents, normalize_whitespace, split_documents
from .types import Chunk, CorpusManifest


def build_seed_index() -> dict[str, object]:
    settings = get_settings()
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
    documents = load_documents(settings.raw_corpus_path)
    chunks = split_documents(documents)
    write_chunks(settings.processed_dir / "chunks.jsonl", chunks)
    manifest = build_manifest(documents, chunks)
    write_manifest(settings.processed_dir / "manifest.json", manifest)
    return manifest.to_dict()


def load_chunks(path: Path | None = None) -> list[Chunk]:
    settings = get_settings()
    chunk_path = path or settings.processed_dir / "chunks.jsonl"
    if not chunk_path.exists():
        build_seed_index()
    chunks: list[Chunk] = []
    for line in chunk_path.read_text().splitlines():
        if not line.strip():
            continue
        chunks.append(Chunk(**json.loads(line)))
    return chunks


def load_manifest(path: Path | None = None) -> CorpusManifest:
    settings = get_settings()
    manifest_path = path or settings.processed_dir / "manifest.json"
    if not manifest_path.exists():
        build_seed_index()
    return CorpusManifest(**json.loads(manifest_path.read_text()))


def write_chunks(path: Path, chunks: list[Chunk]) -> None:
    lines = [json.dumps(chunk.to_dict()) for chunk in chunks]
    path.write_text("\n".join(lines) + "\n")


def write_manifest(path: Path, manifest: CorpusManifest) -> None:
    path.write_text(json.dumps(manifest.to_dict(), indent=2) + "\n")


def build_manifest(documents, chunks: list[Chunk]) -> CorpusManifest:
    settings = get_settings()
    source_files = sorted({settings.raw_corpus_path.name})
    document_ids = sorted(document.doc_id for document in documents)
    fingerprint_payload = {
        "corpus_id": settings.raw_corpus_path.stem,
        "source_path": str(settings.raw_corpus_path),
        "source_files": source_files,
        "chunk_size": 420,
        "chunk_overlap": 60,
        "documents": [
            {
                "doc_id": document.doc_id,
                "title": document.title,
                "category": document.category,
                "source": document.source,
                "text": normalize_whitespace(document.text),
            }
            for document in sorted(documents, key=lambda item: item.doc_id)
        ],
    }
    fingerprint = hashlib.sha256(
        json.dumps(fingerprint_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return CorpusManifest(
        corpus_id=settings.raw_corpus_path.stem,
        source_path=str(settings.raw_corpus_path),
        source_files=source_files,
        document_count=len(documents),
        chunk_count=len(chunks),
        chunk_size=420,
        chunk_overlap=60,
        created_at=datetime.now(timezone.utc).isoformat(),
        fingerprint=fingerprint,
        document_ids=document_ids,
    )
