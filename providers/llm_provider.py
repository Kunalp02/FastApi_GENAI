# backend/providers/llm_provider.py

def get_llm(cfg: dict):
    provider = cfg.get("provider", "ollama")
    if provider == "ollama":
        try:
            from langchain_ollama import ChatOllama
            return ChatOllama(model=cfg.get("model"), base_url=cfg.get("base_url"))
        except Exception as e:
            raise RuntimeError(f"Failed to initialize ChatOllama: {e}")
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
