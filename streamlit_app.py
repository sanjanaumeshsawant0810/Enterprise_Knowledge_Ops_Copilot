from __future__ import annotations

import json

import httpx
import pandas as pd
import streamlit as st

from app.config import get_settings

settings = get_settings()
BASE_URL = f"http://{settings.api_host}:{settings.api_port}"

st.set_page_config(page_title=settings.project_title, layout="wide")

st.title(settings.project_title)
st.caption(settings.subtitle)

with st.sidebar:
    st.subheader("Domain")
    st.write(settings.domain)
    st.subheader("Workflow")
    st.write("classify -> retrieve -> rerank -> quality check -> rewrite -> answer -> grounding")

tab_ask, tab_ingest, tab_eval = st.tabs(["Ask", "Ingest", "Eval"])

with tab_ask:
    question = st.text_area("Question", height=120, placeholder="Ask a grounded enterprise question...")
    if st.button("Run question", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            with st.spinner("Running LangGraph workflow..."):
                response = httpx.post(f"{BASE_URL}/ask", json={"question": question}, timeout=120.0)
            if response.is_success:
                payload = response.json()
                left, right = st.columns([2, 1])
                with left:
                    st.subheader("Final answer")
                    st.write(payload["final_answer"])
                    st.metric("Confidence", f"{payload['confidence']:.2f}")
                    st.metric("Latency (ms)", f"{payload['latency_ms']:.0f}")
                    st.write(f"Unsupported: `{payload['unsupported']}`")
                    if payload.get("rewritten_question"):
                        st.write(f"Rewritten question: `{payload['rewritten_question']}`")
                with right:
                    st.subheader("Citations")
                    st.json(payload["citations"])
                    st.subheader("Graph trace")
                    st.json(payload["graph_trace"])
                st.subheader("Retrieved chunks")
                st.dataframe(pd.DataFrame(payload["retrieved_docs"]))
            else:
                st.error(response.text)

with tab_ingest:
    st.write("Load the local corpus and build the Chroma index.")
    input_dir = st.text_input("Input directory", value=str(settings.corpus_dir))
    reset_collection = st.checkbox("Reset Chroma collection first", value=False)
    if st.button("Run ingestion"):
        with st.spinner("Indexing corpus..."):
            response = httpx.post(
                f"{BASE_URL}/ingest",
                json={"input_dir": input_dir, "reset_collection": reset_collection},
                timeout=300.0,
            )
        if response.is_success:
            st.success("Ingestion complete.")
            st.json(response.json())
        else:
            st.error(response.text)

with tab_eval:
    st.write("Paste evaluation examples as JSON.")
    seed = [
        {
            "question": "How do I reset my account password?",
            "expected_answer_summary": "Use the password reset flow in the account settings or sign-in page.",
            "expected_source": "sample_support_policy.md",
            "question_type": "process",
        }
    ]
    eval_json = st.text_area("Evaluation examples", value=json.dumps(seed, indent=2), height=260)
    if st.button("Run evaluation"):
        try:
            examples = json.loads(eval_json)
        except json.JSONDecodeError as exc:
            st.error(f"Invalid JSON: {exc}")
        else:
            with st.spinner("Evaluating examples..."):
                response = httpx.post(f"{BASE_URL}/evaluate", json={"examples": examples}, timeout=300.0)
            if response.is_success:
                st.json(response.json())
            else:
                st.error(response.text)

