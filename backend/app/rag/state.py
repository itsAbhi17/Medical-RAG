from typing import TypedDict

from langchain_core.documents import Document


class RAGState(TypedDict, total=False):
    question: str
    is_valid: bool
    validation_message: str
    retrieved_docs: list[Document]
    filtered_docs: list[Document]
    answer: str
    confidence: float
    sources: list[dict]
