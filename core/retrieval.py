# backend/core/retrieval.py
from typing import List, Dict, Any

def retrieve_only(query: str, vectorstore, k: int = 5):
    """
    Returns list of documents (page_content + metadata + score)
    """
    results = vectorstore.similarity_search_with_score(query, k=k)
    out = []
    for doc, score in results:
        out.append({
            "text": doc.page_content,
            "metadata": doc.metadata or {},
            "score": float(1 - score) if isinstance(score, float) else None,
            "distance": float(score) if isinstance(score, float) else None
        })
    return out

def get_retriever_info(vectorstore, config):
    try:
        collection = getattr(vectorstore, "_collection", None)
        count = collection.count() if collection is not None and hasattr(collection, "count") else None
    except Exception:
        count = None
    return {
        "database_path": config["vector_store"]["persist_path"],
        "collection_name": config["vector_store"].get("collection_name", "documents"),
        "embedding_model": config["embeddings"]["model"],
        "total_chunks": count
    }
