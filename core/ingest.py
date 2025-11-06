# backend/core/ingest.py
import os
import requests
from pathlib import Path
from typing import Union
from fastapi import BackgroundTasks
from models.schema import IngestRequest
from utils.pdf_utils import extract_text_from_pdf
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import time

def process_text_and_add(text: str, source: str, vectorstore, embeddings, chunk_size: int, chunk_overlap: int):
    # Create Document and split
    doc = Document(page_content=text, metadata={"source": source})
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents([doc])
    ids = [f"{Path(source).stem}_chunk_{i}" for i in range(len(chunks))]
    vectorstore.add_documents(chunks, ids=ids)
    try:
        vectorstore.persist()
    except Exception:
        pass
    return len(chunks)

def download_pdf(url: str, download_dir: str):
    os.makedirs(download_dir, exist_ok=True)
    filename = Path(url.split("?")[0]).name or f"downloaded_{int(time.time())}.pdf"
    if not filename.lower().endswith(".pdf"):
        filename = filename + ".pdf"
    out_path = Path(download_dir) / filename
    r = requests.get(url, stream=True)
    r.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)
    return str(out_path)

def ingest_file(path: str, vectorstore, embeddings, cfg):
    text = extract_text_from_pdf(path)
    if not text:
        return 0
    return process_text_and_add(text, source=path, vectorstore=vectorstore, embeddings=embeddings,
                                chunk_size=cfg["retrieval"]["chunk_size"], chunk_overlap=cfg["retrieval"]["chunk_overlap"])

def ingest_source_async(req: IngestRequest, vectorstore, embeddings, background_tasks: BackgroundTasks):
    """
    Kick off ingestion as background task and return status marker.
    """
    cfg = None
    # we import config at runtime to avoid circular imports
    import yaml, os
    with open(Path(__file__).parent.parent / "config.yaml", "r") as f:
        cfg = yaml.safe_load(f)
    uploads_dir = Path(__file__).parent.parent / "storage" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    # If a URL
    if req.source and (req.source.startswith("http://") or req.source.startswith("https://")):
        def task_download_and_ingest(url):
            local = download_pdf(url, str(uploads_dir))
            ingest_file(local, vectorstore, embeddings, cfg)
        background_tasks.add_task(task_download_and_ingest, req.source)
        return {"task": "ingest_url_started", "source": req.source}

    # If a local folder
    if req.source and Path(req.source).is_dir():
        def task_folder(folder):
            total = 0
            for p in Path(folder).glob("*.pdf"):
                total += ingest_file(str(p), vectorstore, embeddings, cfg)
            return {"task": "ingest_folder_done", "chunks_added": total}
        background_tasks.add_task(task_folder, req.source)
        return {"task": "ingest_folder_started", "source": req.source}

    # If a local file
    if req.source and Path(req.source).is_file():
        def task_file(path):
            c = ingest_file(path, vectorstore, embeddings, cfg)
            return {"task": "ingest_file_done", "chunks_added": c}
        background_tasks.add_task(task_file, req.source)
        return {"task": "ingest_file_started", "source": req.source}

    # If raw text provided
    if req.text:
        def task_text(text):
            c = process_text_and_add(req.text, source=req.metadata.get("source", "raw_text"), vectorstore=vectorstore,
                                     embeddings=embeddings, chunk_size=cfg["retrieval"]["chunk_size"], chunk_overlap=cfg["retrieval"]["chunk_overlap"])
            return {"task": "ingest_text_done", "chunks_added": c}
        background_tasks.add_task(task_text, req.text)
        return {"task": "ingest_text_started"}

    raise ValueError("Invalid ingest request: provide source (url/path/folder) or text.")
