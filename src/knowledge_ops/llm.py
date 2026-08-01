from __future__ import annotations

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional runtime dependency
    OpenAI = None

from .config import get_settings
from .types import Chunk


PROMPT_TEMPLATE = """You are an enterprise support assistant.
Answer the question using only the provided context.
If the context is insufficient, say UNSUPPORTED.
Return a concise answer and cite the document ids you used.

Question: {question}

Context:
{context}
"""


def generate_answer(question: str, chunks: list[Chunk]) -> str:
    settings = get_settings()
    if not settings.openai_api_key or OpenAI is None:
        return extractive_answer(question, chunks)
    context = "\n\n".join(f"[{chunk.doc_id}] {chunk.text}" for chunk in chunks)
    client = OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(question=question, context=context)}],
        temperature=0.0,
    )
    return response.choices[0].message.content or "UNSUPPORTED"


def extractive_answer(question: str, chunks: list[Chunk]) -> str:
    if not chunks:
        return "UNSUPPORTED"
    top = chunks[0].text
    if len(top) <= 220:
        return top
    return top[:217].rstrip() + "..."
