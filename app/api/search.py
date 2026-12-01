from fastapi import APIRouter

from app.schemas.search import SearchRequest, SearchResponse
from app.services.search_engine import search_chunks
from app.database.repository import get_documents_by_ids


router = APIRouter(prefix="/search", tags=["Search"])


@router.post("/", response_model=SearchResponse)
def search_documents(request: SearchRequest):
    results = search_chunks(query=request.query, top_k=request.top_k)
    document_ids = list({result["document_id"] for result in results})
    documents = get_documents_by_ids(document_ids)

    enriched_results = []

    for result in results:
        document = documents.get(result["document_id"])

        if document is None:
            continue

        enriched_results.append({**result, "title": document.title, "url": document.url, "created_at": document.created_at})

    return {"query": request.query, "results": enriched_results}