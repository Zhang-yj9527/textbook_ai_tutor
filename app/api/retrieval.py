from fastapi import APIRouter, HTTPException

from app.models.retrieval_models import RetrievalRequest, RetrievalResponse
from app.rag.retriever import retrieve_top_k_chunks

router = APIRouter(prefix="/textbook/retrieval", tags=["retrieval"])


@router.post("/search", response_model=RetrievalResponse)
def retrieval_search(payload: RetrievalRequest) -> RetrievalResponse:
    try:
        results = retrieve_top_k_chunks(
            collection_name=payload.collection_name,
            query=payload.query,
            top_k=payload.top_k,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return RetrievalResponse(
        message="retrieval success",
        collection_name=payload.collection_name,
        query=payload.query,
        top_k=payload.top_k,
        result_count=len(results),
        results=results,
    )
