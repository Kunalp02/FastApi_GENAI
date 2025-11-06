# backend/tools/summarize_text.py
from utils.tool_loader import tool

@tool("summarize_text")
def summarize_text(text: str) -> str:
    """
    Simple summarizer wrapper. In practice you may call an LLM or local summarizer.
    """
    if not text:
        return "No text provided."
    # Very simple heuristic summary (first 3 lines)
    lines = text.strip().splitlines()
    return "\n".join(lines[:3])
