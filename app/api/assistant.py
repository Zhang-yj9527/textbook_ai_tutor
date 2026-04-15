from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.models.assistant_models import AssistantRunRequest, AssistantRunResponse
from app.rag.outline_service import build_review_outline
from app.rag.qa_service import answer_question
from app.rag.summary_service import build_chapter_summary

router = APIRouter(prefix="/textbook/assistant", tags=["assistant"])


@router.post("/run", response_model=AssistantRunResponse)
def run_assistant(payload: AssistantRunRequest) -> AssistantRunResponse:
    if payload.task_type == "qa":
        if not payload.collection_name or not payload.question:
            raise HTTPException(status_code=400, detail="qa task requires collection_name and question")

        try:
            answer, chunks, citations = answer_question(
                collection_name=payload.collection_name,
                question=payload.question,
                top_k=payload.top_k,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"assistant qa failed: {exc}") from exc

        return AssistantRunResponse(
            message="assistant qa success",
            task_type="qa",
            result={
                "answer": answer,
                "retrieved_count": len(chunks),
                "citations": citations,
            },
        )

    if payload.task_type in {"summary", "outline"}:
        if not payload.parsed_filename:
            raise HTTPException(status_code=400, detail=f"{payload.task_type} task requires parsed_filename")

        safe_filename = Path(payload.parsed_filename).name
        if safe_filename != payload.parsed_filename:
            raise HTTPException(status_code=400, detail="parsed_filename must be a file name only")

        parsed_file = settings.parsed_dir / safe_filename

        try:
            if payload.task_type == "summary":
                summary, used_len = build_chapter_summary(
                    parsed_file_path=parsed_file,
                    chapter_hint=payload.chapter_hint,
                    max_summary_words=payload.max_summary_words,
                )
                result = {
                    "parsed_filename": safe_filename,
                    "chapter_hint": payload.chapter_hint,
                    "used_text_length": used_len,
                    "summary": summary,
                }
            else:
                outline, used_len = build_review_outline(
                    parsed_file_path=parsed_file,
                    chapter_hint=payload.chapter_hint,
                    max_outline_words=payload.max_outline_words,
                )
                result = {
                    "parsed_filename": safe_filename,
                    "chapter_hint": payload.chapter_hint,
                    "used_text_length": used_len,
                    "outline": outline,
                }
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"assistant {payload.task_type} failed: {exc}") from exc

        return AssistantRunResponse(
            message=f"assistant {payload.task_type} success",
            task_type=payload.task_type,
            result=result,
        )

    raise HTTPException(status_code=400, detail="Unsupported task_type")
