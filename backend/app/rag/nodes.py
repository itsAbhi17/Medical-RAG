import json
import re

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from app.config import settings
from app.rag.state import RAGState
from app.rag.vector_store import similarity_search

_MEDICAL_KEYWORDS = re.compile(
    r"\b(patient|disease|symptom|treatment|diagnosis|therapy|drug|medication|"
    r"clinical|trial|pathology|prognosis|etiology|syndrome|oncology|cardiology|"
    r"infection|vaccine|dose|adverse|biomarker|genetic|surgery|radiology|"
    r"epidemiology|pharmacology|metabolism|hypertension|diabetes|cancer|"
    r"study|research|paper|literature|medical|health|hospital|physician)\b",
    re.IGNORECASE,
)


def _llm() -> ChatAnthropic:
    return ChatAnthropic(
        model=settings.llm_model,
        api_key=settings.anthropic_api_key,
        temperature=0.2,
        max_tokens=1024,
    )


def validate_question(state: RAGState) -> dict:
    question = (state.get("question") or "").strip()
    if len(question) < 5:
        return {
            "is_valid": False,
            "validation_message": "Please ask a more specific medical research question (at least 5 characters).",
        }
    if len(question) > 2000:
        return {
            "is_valid": False,
            "validation_message": "Question is too long. Please keep it under 2000 characters.",
        }
    if not _MEDICAL_KEYWORDS.search(question):
        return {
            "is_valid": False,
            "validation_message": (
                "This assistant answers evidence-based medical research questions. "
                "Rephrase your question with medical or research context."
            ),
        }
    return {"is_valid": True, "validation_message": ""}


def retrieve_documents(state: RAGState) -> dict:
    question = state["question"]
    results = similarity_search(question)
    docs = [doc for doc, _ in results]
    return {"retrieved_docs": docs}


def filter_documents(state: RAGState) -> dict:
    question = state["question"]
    results = similarity_search(question, k=settings.retrieve_k)
    filtered = [
        doc
        for doc, score in results
        if score >= settings.filter_min_score
    ]
    if not filtered and results:
        filtered = [results[0][0]]
    return {"filtered_docs": filtered}


def generate_answer(state: RAGState) -> dict:
    docs = state.get("filtered_docs") or []
    context_blocks = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        context_blocks.append(f"[{i}] Source: {source}\n{doc.page_content}")

    context = "\n\n---\n\n".join(context_blocks) if context_blocks else "No relevant documents in the knowledge base."

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a medical research assistant. Answer ONLY using the provided context. "
                "If the context is insufficient, say so clearly. "
                "Use cautious, evidence-based language. Do not provide personal medical advice. "
                "Cite sources using bracket numbers like [1], [2] that match the context blocks.",
            ),
            (
                "human",
                "Question: {question}\n\nContext:\n{context}\n\nProvide a clear, structured answer with citations.",
            ),
        ]
    )
    messages = prompt.format_messages(question=state["question"], context=context)
    response = _llm().invoke(messages)
    answer = response.content if isinstance(response.content, str) else str(response.content)

    sources = [
        {
            "id": i,
            "source": doc.metadata.get("source", "unknown"),
            "excerpt": doc.page_content[:280] + ("..." if len(doc.page_content) > 280 else ""),
        }
        for i, doc in enumerate(docs, start=1)
    ]
    return {"answer": answer, "sources": sources}


def score_confidence(state: RAGState) -> dict:
    docs = state.get("filtered_docs") or []
    answer = state.get("answer") or ""

    if not docs:
        return {"confidence": 0.15}

    results = similarity_search(state["question"], k=min(3, len(docs)))
    retrieval_scores = [s for _, s in results]
    avg_retrieval = sum(retrieval_scores) / len(retrieval_scores) if retrieval_scores else 0.0

    citation_hits = sum(1 for i in range(1, len(docs) + 1) if f"[{i}]" in answer)
    citation_ratio = citation_hits / max(len(docs), 1)

    heuristic = 0.5 * avg_retrieval + 0.3 * min(len(docs) / 5.0, 1.0) + 0.2 * citation_ratio
    confidence = round(min(max(heuristic, 0.1), 0.95), 2)

    if settings.anthropic_api_key and len(answer) > 50:
        try:
            llm = _llm()
            score_prompt = [
                SystemMessage(
                    content=(
                        "Rate confidence 0.0-1.0 that the answer is well-supported by the context "
                        "for a medical research Q&A system. Reply with JSON only: "
                        '{"confidence": 0.0, "reason": "brief"}'
                    )
                ),
                HumanMessage(
                    content=json.dumps(
                        {
                            "question": state["question"],
                            "answer": answer[:1500],
                            "context_preview": [d.page_content[:200] for d in docs[:3]],
                        }
                    )
                ),
            ]
            raw = llm.invoke(score_prompt).content
            if isinstance(raw, str):
                match = re.search(r"\{[^{}]*\"confidence\"[^{}]*\}", raw)
                if match:
                    parsed = json.loads(match.group())
                    llm_score = float(parsed.get("confidence", confidence))
                    confidence = round(0.6 * confidence + 0.4 * llm_score, 2)
        except Exception:
            pass

    return {"confidence": confidence}
