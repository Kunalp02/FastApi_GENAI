# backend/providers/vector_provider.py
from pathlib import Path

def get_vectorstore(cfg: dict, embeddings):
    provider = cfg.get("provider", "chroma")
    if provider == "chroma":
        try:
            # try langchain Chroma or chromadb based import
            from langchain_chroma import Chroma 
            persist_path = str(Path(cfg.get("persist_path")).resolve())
            return Chroma(persist_directory=persist_path, collection_name=cfg.get("collection_name", "documents"), embedding_function=embeddings)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Chroma vectorstore: {e}")
    else:
        raise ValueError(f"Unsupported vectorstore provider: {provider}")
