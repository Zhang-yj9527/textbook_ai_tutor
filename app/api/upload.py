from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.services.document_parser import parse_document, save_parsed_text

router = APIRouter(prefix="/textbook", tags=["textbook"])

ALLOWED_SUFFIXES = {".pdf", ".txt", ".docx"}


@router.post("/upload")
async def upload_textbook(file: UploadFile = File(...)) -> dict:
    safe_filename = Path(file.filename or "").name
    if not safe_filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    if safe_filename != (file.filename or ""):
        raise HTTPException(status_code=400, detail="Filename must not contain path")

    suffix = Path(safe_filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail="Only .pdf, .txt, .docx are supported")

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = settings.upload_dir / safe_filename

    max_bytes = settings.max_upload_mb * 1024 * 1024
    total_size = 0

    try:
        with open(save_path, "wb") as f:
            while True:
                chunk = await file.read(settings.upload_chunk_size)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > max_bytes:
                    f.close()
                    if save_path.exists():
                        save_path.unlink()
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Max allowed size is {settings.max_upload_mb} MB",
                    )
                f.write(chunk)
    finally:
        await file.close()

    if total_size == 0:
        if save_path.exists():
            save_path.unlink()
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        parsed_text = parse_document(save_path)
        parsed_path = save_parsed_text(safe_filename, parsed_text, settings.parsed_dir)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "message": "upload and parse success",
        "filename": safe_filename,
        "saved_path": str(save_path),
        "size": total_size,
        "parsed_filename": parsed_path.name,
        "parsed_path": str(parsed_path),
        "parsed_char_count": len(parsed_text),
    }
