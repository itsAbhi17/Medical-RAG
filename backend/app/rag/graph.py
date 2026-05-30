from langgraph.graph import END, START, StateGraph

from app.rag.nodes import (
    filter_documents,
    generate_answer,
    retrieve_documents,
    score_confidence,
    validate_question,
)
from app.rag.state import RAGState


def _route_after_validate(state: RAGState) -> str:
    return "retrieve" if state.get("is_valid") else "end_invalid"


def build_rag_graph():
    graph = StateGraph(RAGState)

    graph.add_node("validate", validate_question)
    graph.add_node("retrieve", retrieve_documents)
    graph.add_node("filter", filter_documents)
    graph.add_node("generate", generate_answer)
    graph.add_node("score", score_confidence)

    graph.add_edge(START, "validate")
    graph.add_conditional_edges(
        "validate",
        _route_after_validate,
        {"retrieve": "retrieve", "end_invalid": END},
    )
    graph.add_edge("retrieve", "filter")
    graph.add_edge("filter", "generate")
    graph.add_edge("generate", "score")
    graph.add_edge("score", END)

    return graph.compile()


rag_graph = build_rag_graph()


def run_rag(question: str) -> dict:
    result = rag_graph.invoke({"question": question})
    if not result.get("is_valid"):
        return {
            "answer": result.get("validation_message", "Invalid question."),
            "confidence": 0.0,
            "sources": [],
            "is_valid": False,
        }
    return {
        "answer": result.get("answer", ""),
        "confidence": result.get("confidence", 0.0),
        "sources": result.get("sources", []),
        "is_valid": True,
    }
