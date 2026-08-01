from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from knowledge_ops.eval import evaluate
from knowledge_ops.graph import run_graph
from knowledge_ops.index import build_seed_index


st.set_page_config(page_title="Enterprise Knowledge Ops Copilot", layout="wide")

st.title("Enterprise Knowledge Ops Copilot")
st.caption("Agentic RAG starter over a seed enterprise support corpus")

with st.sidebar:
    st.subheader("Actions")
    if st.button("Build / Refresh Index", use_container_width=True):
        manifest = build_seed_index()
        st.success(f"Indexed {manifest['document_count']} docs into {manifest['chunk_count']} chunks.")
    if st.button("Run Evaluation", use_container_width=True):
        summary = evaluate()
        st.session_state["latest_eval"] = summary
        st.success("Evaluation complete.")

question = st.text_input("Ask a question", value="How long are audit logs retained?")

if st.button("Ask", type="primary", use_container_width=True):
    st.session_state["latest_answer"] = run_graph(question)

answer = st.session_state.get("latest_answer")
if answer:
    st.subheader("Answer")
    st.write(answer.answer)
    left, right = st.columns(2)
    left.metric("Confidence", f"{answer.confidence:.3f}")
    right.metric("Unsupported", "Yes" if answer.unsupported else "No")
    st.subheader("Trace")
    st.code(" > ".join(answer.trace))
    st.subheader("Citations")
    st.json(answer.citations)

summary = st.session_state.get("latest_eval")
if summary:
    st.subheader("Evaluation Summary")
    metrics = st.columns(3)
    metrics[0].metric("Answer Accuracy", summary["answer_accuracy"])
    metrics[1].metric("Citation Hit Rate", summary["citation_hit_rate"])
    metrics[2].metric("Unsupported Rate", summary["unsupported_rate"])
    st.dataframe(summary["results"], use_container_width=True)
