from __future__ import annotations

import math
import re
from collections import Counter

from .index import load_chunks
from .types import Chunk

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


class HybridRetriever:
    def __init__(self, chunks: list[Chunk] | None = None) -> None:
        self.chunks = chunks or load_chunks()
        self.chunk_tokens = [tokenize(chunk.text) for chunk in self.chunks]
        self.doc_freq = self._document_frequency(self.chunk_tokens)
        self.avg_len = sum(len(tokens) for tokens in self.chunk_tokens) / max(len(self.chunk_tokens), 1)

    def search(self, query: str, top_k: int = 5) -> list[Chunk]:
        query_tokens = tokenize(query)
        scored: list[Chunk] = []
        for chunk, tokens in zip(self.chunks, self.chunk_tokens):
            lexical = self._bm25_score(query_tokens, tokens)
            overlap = self._overlap_score(query_tokens, tokens)
            score = (0.8 * lexical) + (0.2 * overlap)
            if score <= 0:
                continue
            scored.append(
                Chunk(
                    **{
                        **chunk.to_dict(),
                        "score": score,
                    }
                )
            )
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    def _document_frequency(self, tokenized_chunks: list[list[str]]) -> Counter[str]:
        counts: Counter[str] = Counter()
        for tokens in tokenized_chunks:
            counts.update(set(tokens))
        return counts

    def _bm25_score(self, query_tokens: list[str], doc_tokens: list[str], k1: float = 1.5, b: float = 0.75) -> float:
        if not doc_tokens:
            return 0.0
        doc_len = len(doc_tokens)
        term_counts = Counter(doc_tokens)
        score = 0.0
        total_docs = max(len(self.chunk_tokens), 1)
        for term in query_tokens:
            freq = term_counts.get(term, 0)
            if freq == 0:
                continue
            doc_freq = self.doc_freq.get(term, 0)
            idf = math.log(1 + ((total_docs - doc_freq + 0.5) / (doc_freq + 0.5)))
            denom = freq + k1 * (1 - b + b * (doc_len / max(self.avg_len, 1)))
            score += idf * ((freq * (k1 + 1)) / denom)
        return score

    def _overlap_score(self, query_tokens: list[str], doc_tokens: list[str]) -> float:
        if not query_tokens or not doc_tokens:
            return 0.0
        overlap = len(set(query_tokens) & set(doc_tokens))
        return overlap / max(len(set(query_tokens)), 1)

