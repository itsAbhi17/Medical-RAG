# Medical Research Assistant (RAG)

End-to-end evidence-based medical Q&A: **FastAPI**, **LangGraph** (5-node pipeline), **LangChain**, **ChromaDB**, **Claude 3.5 Haiku**, **HuggingFace embeddings**, and a **React + Tailwind** frontend.

## Architecture

```mermaid
flowchart LR
  Q[User question] --> V[validate]
  V --> R[retrieve]
  R --> F[filter]
  F --> G[generate]
  G --> S[score]
  S --> A[Answer + confidence + citations]
  U[PDF/TXT upload] --> C[Chunk + embed]
  C --> DB[(ChromaDB)]
  R --> DB
  F --> DB
```

| Node | Role |
|------|------|
| **validate** | Ensures medical/research context and safe input length |
| **retrieve** | Top-k similarity search in ChromaDB |
| **filter** | Drops low-relevance chunks by score threshold |
| **generate** | Claude 3.5 Haiku answer grounded in context with `[n]` citations |
| **score** | Heuristic + optional LLM blend for confidence (0–1) |

## Prerequisites

- Python 3.11+
- Node.js 20+
- [Anthropic API key](https://console.anthropic.com/) for Claude 3.5 Haiku

## One-command start (Windows)

From the project root:

```cmd
start.cmd
```

Or:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

This installs dependencies, seeds sample data, starts API + UI in the background, and prints URLs when ready.

## Quick start (manual)

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # add ANTHROPIC_API_KEY
python scripts/seed_sample.py   # optional demo document
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The Vite dev server proxies `/api` to the backend.

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/chat` | `{ "question": "..." }` → answer, confidence, sources |
| `POST` | `/api/upload` | `multipart/form-data` file (PDF/TXT) → chunks indexed |
| `GET` | `/api/stats` | Chunk count in vector store |
| `GET` | `/health` | Health check |

## Configuration

See `backend/.env.example`:

- `ANTHROPIC_API_KEY` — required for generation and scoring
- `EMBEDDING_MODEL` — default `sentence-transformers/all-MiniLM-L6-v2`
- `CHROMA_PERSIST_DIR` — local vector DB path
- `LLM_MODEL` — default `claude-3-5-haiku-20241022`

## Disclaimer

For **research and education only**. Not a substitute for professional medical advice, diagnosis, or treatment.
