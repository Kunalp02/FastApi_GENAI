# backend/providers/embedding_provider.py
from pathlib import Path

def get_embeddings(cfg: dict):
    provider = cfg.get("provider", "ollama")
    if provider == "ollama":
        try:
            from langchain_ollama import OllamaEmbeddings
            return OllamaEmbeddings(model=cfg.get("model"), base_url=cfg.get("base_url"))
        except Exception as e:
            raise RuntimeError(f"Failed to import OllamaEmbeddings: {e}")
    elif provider == "openai":
        try:
            from langchain.embeddings import OpenAIEmbeddings
            return OpenAIEmbeddings()
        except Exception as e:
            raise RuntimeError(f"Failed to import OpenAIEmbeddings: {e}")
    else:
        raise ValueError(f"Unsupported embeddings provider: {provider}")
