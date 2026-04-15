from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.models.summary_models import ChapterSummaryRequest, ChapterSummaryResponse
from app.rag.summary_service import build_chapter_summary

router = APIRouter(prefix="/textbook/summary", tags=["summary"])


@router.post("/chapter", response_model=ChapterSummaryResponse)
def chapter_summary(payload: ChapterSummaryRequest) -> ChapterSummaryResponse:
    safe_filename = Path(payload.parsed_filename).name
    if safe_filename != payload.parsed_filename:
        raise HTTPException(status_code=400, detail="parsed_filename must be a file name only")

    parsed_file = settings.parsed_dir / safe_filename

    try:
        summary, used_text_length = build_chapter_summary(
            parsed_file_path=parsed_file,
            chapter_hint=payload.chapter_hint,
            max_summary_words=payload.max_summary_words,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"summary failed: {exc}") from exc

    return ChapterSummaryResponse(
        message="summary success",
        parsed_filename=safe_filename,
        chapter_hint=payload.chapter_hint,
        used_text_length=used_text_length,
        summary=summary,
    )
