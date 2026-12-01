from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.database.repository import get_all_documents


router = APIRouter(prefix="/documents", tags=["Documents"])


class DocumentResponse(BaseModel):
    id: int
    title: str
    url: str
    created_at: datetime


@router.get("/", response_model=list[DocumentResponse])
def list_documents():
    documents = get_all_documents()

    return [
        {
            "id": document.id,
            "title": document.title,
            "url": document.url,
            "created_at": document.created_at,
        }
        for document in documents
    ]
