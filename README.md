# Enterprise Knowledge Ops Copilot

Enterprise Knowledge Ops Copilot is a portfolio-grade RAG project for grounded question answering over enterprise-style documents.

The current repo is built around a fictional SaaS support and policy corpus so the system can run end to end without waiting on external data collection. The important part is the engineering shape: one canonical RAG engine, traceable corpus fingerprints, evaluation outputs, and a hostile demo path that exposes failure modes instead of hiding them.

## What This Project Does

- Ingests a document corpus and writes a chunk index
- Answers questions with retrieved evidence and citations
- Runs a standard evaluation set
- Runs a hostile demo set with harder trust-oriented cases
- Writes traceable outputs that include the corpus fingerprint used for the run

## Current Architecture

### Canonical engine

The only real implementation lives in [`src/knowledge_ops`](</Users/sanjanasawant/Documents/RAG industry/src/knowledge_ops>).

This layer owns:

- corpus loading
- chunking
- indexing
- retrieval
- answer generation
- LangGraph orchestration
- evaluation

### Transitional shell

[`app/`](</Users/sanjanasawant/Documents/RAG industry/app>) is now a compatibility layer only.

It exists to preserve older entrypoints, but it should not contain the source of truth for behavior. If you change RAG behavior, retrieval, or evaluation logic, change [`src/knowledge_ops`](</Users/sanjanasawant/Documents/RAG industry/src/knowledge_ops>) only.

## Why This Repo Is Structured This Way

This project is trying to prove more than “a chatbot can answer one question.”

It is designed to show:

- one canonical engine
- one identifiable corpus state
- one measurable evaluation path
- one reproducible demo path

That is why the repo includes:

- a corpus manifest
- a corpus fingerprint
- standard eval outputs
- a hostile demo report

## Current Corpus

The seed corpus is a synthetic enterprise support and policy dataset at:

- [data/raw/apertureops_support_docs.json](/Users/sanjanasawant/Documents/RAG industry/data/raw/apertureops_support_docs.json:1)

It currently contains:

- `30` documents
- `30` chunks

This is a starter corpus for system development. Later, it can be swapped for real public documents while keeping the same manifest and evaluation flow.

## Traceability

Every ingest run writes a manifest at:

- [data/processed/manifest.json](/Users/sanjanasawant/Documents/RAG industry/data/processed/manifest.json:1)

The manifest records:

- `corpus_id`
- `source_path`
- `source_files`
- `document_count`
- `chunk_count`
- `chunk_size`
- `chunk_overlap`
- `created_at`
- `fingerprint`
- `document_ids`

The `fingerprint` is a SHA-256 hash over normalized corpus contents plus chunking settings. That gives each corpus state a stable identity.

Every evaluation output is tied back to that fingerprint so you can tell whether a result changed because of:

- corpus changes
- retrieval/config changes
- model changes

## Evaluation Paths

### Standard evaluation

The default eval set lives at:

- [data/eval/questions.jsonl](/Users/sanjanasawant/Documents/RAG industry/data/eval/questions.jsonl:1)

It measures:

- answer accuracy
- citation hit rate
- unsupported rate

Latest outputs are written to:

- [data/analysis/latest_eval.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/latest_eval.json:1)
- [data/analysis/latest_eval.csv](/Users/sanjanasawant/Documents/RAG industry/data/analysis/latest_eval.csv:1)

### Hostile demo

The hostile demo set lives at:

- [data/eval/hostile_demo.json](/Users/sanjanasawant/Documents/RAG industry/data/eval/hostile_demo.json:1)

It includes harder cases such as:

- normal fact questions
- process questions
- policy questions
- unsupported questions that should abstain

The hostile demo report is written to:

- [data/analysis/hostile_demo_latest.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/hostile_demo_latest.json:1)

This is the more important trust report, because it surfaces where the system still answers too aggressively or cites the wrong document.

## Stack

- LangGraph
- FastAPI
- Streamlit
- OpenAI-compatible LLM interface
- lexical retrieval baseline
- optional local or hosted model configuration via `.env`

The current default path is intentionally lightweight and runnable from the repo root.

## Quick Start

```bash
cd "/Users/sanjanasawant/Documents/RAG industry"
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

## Step By Step Run Guide

Follow this exact order from the repo root.

### 1. Open the project

```bash
cd "/Users/sanjanasawant/Documents/RAG industry"
```

### 2. Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -e .
```

### 4. Add optional environment settings

```bash
cp .env.example .env
```

If you want a hosted model later, add values in `.env` for:

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

The project still runs without an API key. In that mode it falls back to extractive answering over retrieved chunks.

### 5. Build the corpus index

```bash
python scripts/ingest_corpus.py
```

This writes:

- the chunk store
- the corpus manifest
- the corpus fingerprint

### 6. Run the standard evaluation

```bash
python scripts/run_eval.py
```

This writes the standard evaluation outputs to:

- [data/analysis/latest_eval.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/latest_eval.json:1)
- [data/analysis/latest_eval.csv](/Users/sanjanasawant/Documents/RAG industry/data/analysis/latest_eval.csv:1)

### 7. Run the hostile demo evaluation

```bash
python scripts/hostile_demo.py
```

This writes the harder trust-oriented report to:

- [data/analysis/hostile_demo_latest.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/hostile_demo_latest.json:1)

### 8. Launch the interactive UI

```bash
streamlit run ui/streamlit_app.py
```

Then open:

- `http://localhost:8501`

### 9. Optional: run the API

Only do this if you want the API entrypoint.

```bash
uvicorn knowledge_ops.app:app --reload
```

The API will be available at:

- `http://127.0.0.1:8000`

### 10. Ask one direct question from the terminal

```bash
python scripts/ask.py "How long are audit logs retained?"
```

## One Copy-Paste Run Flow

If you want the shortest end-to-end path:

```bash
cd "/Users/sanjanasawant/Documents/RAG industry"
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
python scripts/ingest_corpus.py
python scripts/run_eval.py
python scripts/hostile_demo.py
streamlit run ui/streamlit_app.py
```

Run the core flow:

```bash
python scripts/ingest_corpus.py
python scripts/run_eval.py
python scripts/hostile_demo.py
```

Run the interactive UI:

```bash
streamlit run ui/streamlit_app.py
```

Run the API if needed:

```bash
uvicorn knowledge_ops.app:app --reload
```

## Recommended Working Flow

Use this order:

```bash
cd "/Users/sanjanasawant/Documents/RAG industry"
source .venv/bin/activate
python scripts/ingest_corpus.py
python scripts/run_eval.py
python scripts/hostile_demo.py
streamlit run ui/streamlit_app.py
```

What each step does:

1. `ingest_corpus.py` builds the chunk index and writes the manifest
2. `run_eval.py` writes the standard evaluation outputs
3. `hostile_demo.py` writes the trust-oriented demo report
4. `streamlit run ...` opens the interactive UI

## What To Check After Running

After the commands finish, verify these outputs:

1. The manifest exists at [data/processed/manifest.json](/Users/sanjanasawant/Documents/RAG industry/data/processed/manifest.json:1)
2. The standard eval exists at [data/analysis/latest_eval.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/latest_eval.json:1)
3. The hostile demo report exists at [data/analysis/hostile_demo_latest.json](/Users/sanjanasawant/Documents/RAG industry/data/analysis/hostile_demo_latest.json:1)
4. The Streamlit app opens at `http://localhost:8501`

## Main Entry Points

Canonical scripts:

- [scripts/ingest_corpus.py](/Users/sanjanasawant/Documents/RAG industry/scripts/ingest_corpus.py:1)
- [scripts/ask.py](/Users/sanjanasawant/Documents/RAG industry/scripts/ask.py:1)
- [scripts/run_eval.py](/Users/sanjanasawant/Documents/RAG industry/scripts/run_eval.py:1)
- [scripts/hostile_demo.py](/Users/sanjanasawant/Documents/RAG industry/scripts/hostile_demo.py:1)

Canonical app paths:

- [src/knowledge_ops/app.py](/Users/sanjanasawant/Documents/RAG industry/src/knowledge_ops/app.py:1)
- [ui/streamlit_app.py](/Users/sanjanasawant/Documents/RAG industry/ui/streamlit_app.py:1)

## Known Current Limitations

- The corpus is still synthetic, not public production data
- The standard eval set is relatively friendly
- The hostile demo already shows that abstention behavior needs improvement
- The UI is functional but still closer to an engineering console than a polished product demo

## Safe Way To Swap In Real Documents Later

Do not change everything at once.

Use this process:

1. keep the manifest schema the same
2. replace the seed corpus with real public docs
3. rerun `python scripts/ingest_corpus.py`
4. confirm the corpus fingerprint changed
5. rerun `python scripts/hostile_demo.py`
6. compare the new hostile report against the old one

Rule:

- do not change retrieval logic and corpus at the same time

That is how you keep the results interpretable.

## Project Goal

The real goal of this repo is to demonstrate:

- a measurable RAG system
- grounded answers with citations
- traceable evaluation artifacts
- honest failure exposure

That is a stronger portfolio artifact than a generic “chat with your docs” demo.
