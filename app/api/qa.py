from fastapi import APIRouter, HTTPException

from app.models.qa_models import QARequest, QAResponse
from app.rag.qa_service import answer_question

router = APIRouter(prefix="/textbook/qa", tags=["qa"])


@router.post("/ask", response_model=QAResponse)
def ask_question(payload: QARequest) -> QAResponse:
    try:
        answer, chunks, citations = answer_question(
            collection_name=payload.collection_name,
            question=payload.question,
            top_k=payload.top_k,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"QA request failed: {exc}") from exc

    return QAResponse(
        message="qa success",
        collection_name=payload.collection_name,
        question=payload.question,
        answer=answer,
        retrieved_count=len(chunks),
        citations=citations,
    )
