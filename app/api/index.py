from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.models.index_models import BuildIndexRequest, BuildIndexResponse
from app.rag.index_builder import build_index_from_parsed_file

router = APIRouter(prefix="/textbook/index", tags=["index"])


@router.post("/build", response_model=BuildIndexResponse)
def build_index(payload: BuildIndexRequest) -> BuildIndexResponse:
    raw_name = payload.parsed_filename or payload.parsed_path
    if not raw_name:
        raise HTTPException(status_code=400, detail="Provide parsed_filename or parsed_path")

    safe_parsed_filename = Path(raw_name).name
    if payload.parsed_filename and safe_parsed_filename != payload.parsed_filename:
        raise HTTPException(status_code=400, detail="parsed_filename must be a file name only")

    parsed_file = settings.parsed_dir / safe_parsed_filename
    if not parsed_file.exists():
        raise HTTPException(status_code=404, detail=f"Parsed file not found: {safe_parsed_filename}")

    if payload.chunk_overlap >= payload.chunk_size:
        raise HTTPException(status_code=400, detail="chunk_overlap must be smaller than chunk_size")

    try:
        collection_name, chunk_count = build_index_from_parsed_file(
            parsed_file_path=parsed_file,
            collection_name=payload.collection_name,
            reset_collection=payload.reset_collection,
            chunk_size=payload.chunk_size,
            chunk_overlap=payload.chunk_overlap,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return BuildIndexResponse(
        message="index build success",
        parsed_filename=safe_parsed_filename,
        collection_name=collection_name,
        chunk_count=chunk_count,
        vectorstore_dir=str(settings.vectorstore_dir),
    )
