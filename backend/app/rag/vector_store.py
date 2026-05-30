from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from app.config import settings

_COLLECTION = "medical_papers"


def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def get_vector_store() -> Chroma:
    Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return Chroma(
        client=client,
        collection_name=_COLLECTION,
        embedding_function=get_embeddings(),
    )


def add_documents(docs: list[Document]) -> int:
    if not docs:
        return 0
    store = get_vector_store()
    store.add_documents(docs)
    return len(docs)


def similarity_search(query: str, k: int | None = None) -> list[tuple[Document, float]]:
    k = k or settings.retrieve_k
    store = get_vector_store()
    results = store.similarity_search_with_relevance_scores(query, k=k)
    return [(doc, float(score)) for doc, score in results]
