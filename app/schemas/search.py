from pydantic import BaseModel, Field
from datetime import datetime

class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)


class SearchResult(BaseModel):
    chunk_id: int
    document_id: int
    chunk_index: int
    text: str
    # distance: float
    similarity: float
    title: str
    url: str
    created_at: datetime


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    