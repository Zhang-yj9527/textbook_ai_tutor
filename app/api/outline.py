from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.models.outline_models import OutlineRequest, OutlineResponse
from app.rag.outline_service import build_review_outline

router = APIRouter(prefix="/textbook/outline", tags=["outline"])


@router.post("/chapter", response_model=OutlineResponse)
def chapter_outline(payload: OutlineRequest) -> OutlineResponse:
    safe_filename = Path(payload.parsed_filename).name
    if safe_filename != payload.parsed_filename:
        raise HTTPException(status_code=400, detail="parsed_filename must be a file name only")

    parsed_file = settings.parsed_dir / safe_filename

    try:
        outline, used_text_length = build_review_outline(
            parsed_file_path=parsed_file,
            chapter_hint=payload.chapter_hint,
            max_outline_words=payload.max_outline_words,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"outline failed: {exc}") from exc

    return OutlineResponse(
        message="outline success",
        parsed_filename=safe_filename,
        chapter_hint=payload.chapter_hint,
        used_text_length=used_text_length,
        outline=outline,
    )
