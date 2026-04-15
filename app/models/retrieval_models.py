from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    collection_name: str = Field(..., description="Chroma collection name")
    query: str = Field(..., min_length=1, description="User query")
    top_k: int = Field(default=4, ge=1, le=10)


class RetrievedChunk(BaseModel):
    content: str
    distance: float
    similarity: float
    source_file: str | None = None
    chunk_index: int | None = None


class RetrievalResponse(BaseModel):
    message: str
    collection_name: str
    query: str
    top_k: int
    result_count: int
    results: list[RetrievedChunk]
