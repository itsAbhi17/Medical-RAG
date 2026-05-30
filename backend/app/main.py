from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import settings
from app.rag.vector_store import get_vector_store


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_vector_store()
    yield


app = FastAPI(
    title="Medical Research Assistant (RAG)",
    description="Evidence-based medical Q&A with LangGraph, ChromaDB, and Claude 3.5 Haiku",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
