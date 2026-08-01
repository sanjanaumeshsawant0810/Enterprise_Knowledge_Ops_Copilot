from __future__ import annotations

from typing import TypedDict

from .rag import ask
from .retrieval import HybridRetriever
from .types import AnswerResult

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover - optional runtime dependency
    END = START = StateGraph = None


class GraphState(TypedDict, total=False):
    question: str
    route: str
    result: AnswerResult


def run_graph(question: str) -> AnswerResult:
    if StateGraph is None:
        result = ask(question, trace_prefix=["graph_fallback"])
        result.graph_enabled = False
        return result

    retriever = HybridRetriever()

    def classify_query(state: GraphState) -> GraphState:
        state["route"] = "standard_lookup"
        return state

    def retrieve_and_answer(state: GraphState) -> GraphState:
        state["result"] = ask(state["question"], retriever=retriever, trace_prefix=["classify_query", "retrieve_and_answer"])
        return state

    workflow = StateGraph(GraphState)
    workflow.add_node("classify_query", classify_query)
    workflow.add_node("retrieve_and_answer", retrieve_and_answer)
    workflow.add_edge(START, "classify_query")
    workflow.add_edge("classify_query", "retrieve_and_answer")
    workflow.add_edge("retrieve_and_answer", END)
    app = workflow.compile()
    state = app.invoke({"question": question})
    result = state["result"]
    result.graph_enabled = True
    return result

