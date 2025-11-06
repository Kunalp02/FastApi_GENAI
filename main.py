# backend/app.py
import os
import yaml
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path

# Local imports
from providers.embedding_provider import get_embeddings
from providers.vector_provider import get_vectorstore
from providers.llm_provider import get_llm
from utils.tool_loader import load_tools, run_tool_by_name
from core.ingest import ingest_source_async
from core.query import query_rag, retrieve_only
from core.retrieval import get_retriever_info
from models.schema import IngestRequest, QueryRequest, RunToolRequest

BASE_DIR = Path(__file__).parent

# Load config
with open(BASE_DIR / "config.yaml", "r") as f:
    CONFIG = yaml.safe_load(f)

# Prepare storage folders
os.makedirs(BASE_DIR / "storage", exist_ok=True)
os.makedirs(BASE_DIR / "storage/uploads", exist_ok=True)
os.makedirs(Path(CONFIG["vector_store"]["persist_path"]).parent, exist_ok=True)

# Initialize providers (singletons)
embeddings = get_embeddings(CONFIG["embeddings"])
vectorstore = get_vectorstore(CONFIG["vector_store"], embeddings)
llm = get_llm(CONFIG["llm"])

# Preload tools and agents
TOOLS = load_tools(Path(__file__).parent / "tools")
# Note: agents import vectorstore and llm when used

app = FastAPI(title="Modular Local RAG Backend")

# Allow all origins during local dev (be explicit in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/ingest")
async def ingest(req: IngestRequest, background_tasks: BackgroundTasks):
    """
    Ingest: accepts source which can be:
      - path to folder with pdfs
      - path to single pdf file
      - URL to a pdf
      - raw text (as 'text' field)
    """
    try:
        task = ingest_source_async(req, vectorstore, embeddings, background_tasks)
        return {"status": "started", "detail": task}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/query")
async def query(req: QueryRequest):
    """
    Full RAG query: retrieve + generate using the RAG agent
    """
    try:
        top_k = req.top_k or CONFIG["retrieval"]["top_k"]
        answer = query_rag(req.query, vectorstore, llm, top_k=top_k)
        return {"answer": answer}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/retrieve")
async def retrieve(query: str, n: int = None):
    try:
        k = n or CONFIG["retrieval"]["top_k"]
        results = retrieve_only(query, vectorstore, k)
        return {"results": results}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/db_info")
async def db_info():
    try:
        info = get_retriever_info(vectorstore, CONFIG)
        return info
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/clear_db")
async def clear_db():
    global vectorstore
    try:
        # Best-effort: attempt to delete/reset collection
        vectorstore.delete_collection()
        # Recreate instance
        vectorstore = get_vectorstore(CONFIG["vector_store"], embeddings)
        return {"status": "cleared"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/tools")
async def list_tools():
    return [{"name": t["name"], "description": t.get("description", "")} for t in TOOLS]

@app.post("/run_tool")
async def run_tool(req: RunToolRequest):
    try:
        result = run_tool_by_name(TOOLS, req.tool, req.args or {})
        return {"result": result}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
