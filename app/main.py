from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.api.assistant import router as assistant_router
from app.api.eval import router as eval_router
from app.api.health import router as health_router
from app.api.index import router as index_router
from app.api.outline import router as outline_router
from app.api.qa import router as qa_router
from app.api.retrieval import router as retrieval_router
from app.api.summary import router as summary_router
from app.api.upload import router as upload_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)
app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(upload_router, prefix=settings.api_prefix)
app.include_router(index_router, prefix=settings.api_prefix)
app.include_router(retrieval_router, prefix=settings.api_prefix)
app.include_router(qa_router, prefix=settings.api_prefix)
app.include_router(summary_router, prefix=settings.api_prefix)
app.include_router(outline_router, prefix=settings.api_prefix)
app.include_router(assistant_router, prefix=settings.api_prefix)
app.include_router(eval_router, prefix=settings.api_prefix)

WEB_INDEX = Path(__file__).resolve().parent / "web" / "index.html"


@app.get("/")
def root() -> dict:
    return {
        "project": settings.app_name,
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health",
        "demo": "/demo",
    }


@app.get("/demo", response_class=FileResponse)
def demo_page() -> FileResponse:
    return FileResponse(WEB_INDEX)
