# Enterprise Knowledge Ops Copilot Report Template

## Problem

Describe the document-search problem in one domain only.

## Architecture

- LangGraph orchestration
- Groq `llama-3.3-70b-versatile`
- Local sentence-transformer embeddings
- Chroma vector store
- BM25 keyword retrieval
- cross-encoder reranking
- FastAPI backend
- Streamlit demo

## Dataset / Corpus

- domain:
- document count:
- source types:
- chunking strategy:

## Evaluation Design

- eval set size:
- question types:
- expected source annotations:
- metrics:

## Results

Compare:

1. baseline vector RAG
2. hybrid retrieval
3. LangGraph agentic RAG

## Failure Cases

Document unsupported answers, missing sources, ambiguous language, and retrieval misses.

## Improvements

List the next credible changes only after reporting current limitations.
