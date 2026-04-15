from pydantic import BaseModel, Field


class QARequest(BaseModel):
    collection_name: str = Field(..., description="Chroma collection name")
    question: str = Field(..., min_length=1, description="User question")
    top_k: int = Field(default=4, ge=1, le=10)


class Citation(BaseModel):
    source_file: str | None = None
    chunk_index: int | None = None
    distance: float
    similarity: float


class QAResponse(BaseModel):
    message: str
    collection_name: str
    question: str
    answer: str
    retrieved_count: int
    citations: list[Citation]
