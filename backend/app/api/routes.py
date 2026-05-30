from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.rag.graph import run_rag
from app.rag.vector_store import add_documents, get_vector_store
from app.services.document_processor import process_upload

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)


class SourceCitation(BaseModel):
    id: int
    source: str
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    confidence: float
    sources: list[SourceCitation]
    is_valid: bool


class UploadResponse(BaseModel):
    filename: str
    chunks_added: int
    message: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    result = run_rag(request.question.strip())
    return ChatResponse(
        answer=result["answer"],
        confidence=result["confidence"],
        sources=[SourceCitation(**s) for s in result["sources"]],
        is_valid=result["is_valid"],
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_paper(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    suffix = file.filename.lower().split(".")[-1]
    if suffix not in ("pdf", "txt", "md"):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported.")

    content = await file.read()
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 15 MB).")

    try:
        docs = process_upload(file.filename, content)
        count = add_documents(docs)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return UploadResponse(
        filename=file.filename,
        chunks_added=count,
        message=f"Indexed {count} chunks from {file.filename}.",
    )


@router.get("/stats")
async def knowledge_base_stats() -> dict:
    store = get_vector_store()
    collection = store._collection  # noqa: SLF001
    return {"document_chunks": collection.count()}
