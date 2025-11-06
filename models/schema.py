# backend/models/schema.py
from pydantic import BaseModel
from typing import Optional, Dict, Any

class IngestRequest(BaseModel):
    source: Optional[str] = None  # url / path / folder
    text: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = None

class RunToolRequest(BaseModel):
    tool: str
    args: Optional[Dict[str, Any]] = None
