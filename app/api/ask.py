from fastapi import APIRouter, Query

from app.database.repository import get_documents_by_ids
from app.schemas.ask import AskResponse
from app.services.answer_generator import generate_answer
from fastapi import APIRouter, HTTPException, Query
from app.services.search_engine import search_chunks


router = APIRouter(prefix="/ask", tags=["Ask"])


@router.get("/", response_model=AskResponse)
def ask_question(q: str = Query(..., min_length=1), top_k: int = Query(default=5, ge=1, le=20)):
    results = search_chunks(query=q, top_k=top_k)
    document_ids = list({result["document_id"] for result in results})
    documents = get_documents_by_ids(document_ids)

    sources = []

    for result in results:
        document = documents.get(result["document_id"])
        if document is None:
            continue
        sources.append({**result, "title": document.title, "url": document.url, "created_at": document.created_at})

    try:
        answer = generate_answer(q, sources)

    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(status_code=502, detail="Ошибка при обращении к Gemini API.") from exc
    
    return {"query": q, "answer": answer, "sources": sources,}
