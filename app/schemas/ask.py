from datetime import datetime
from pydantic import BaseModel, Field


class AskSource(BaseModel):
    chunk_id: int
    document_id: int
    chunk_index: int
    text: str
    similarity: float
    title: str
    url: str
    created_at: datetime


class AskResponse(BaseModel):
    query: str
    answer: str
    sources: list[AskSource]
