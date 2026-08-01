from __future__ import annotations

import json
import re
from pathlib import Path

from .types import Chunk, Document


def load_documents(path: Path) -> list[Document]:
    payload = json.loads(path.read_text())
    return [Document(**item) for item in payload]


def split_documents(
    documents: list[Document],
    chunk_size: int = 420,
    overlap: int = 60,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        text = normalize_whitespace(doc.text)
        start = 0
        chunk_index = 0
        while start < len(text):
            stop = min(len(text), start + chunk_size)
            window = text[start:stop]
            if stop < len(text):
                split_at = max(window.rfind(". "), window.rfind("; "))
                if split_at > 120:
                    stop = start + split_at + 1
                    window = text[start:stop]
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}-chunk-{chunk_index}",
                    doc_id=doc.doc_id,
                    title=doc.title,
                    category=doc.category,
                    source=doc.source,
                    text=window.strip(),
                    chunk_index=chunk_index,
                )
            )
            if stop >= len(text):
                break
            start = max(stop - overlap, start + 1)
            chunk_index += 1
    return chunks


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

