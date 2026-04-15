from pydantic import BaseModel, Field


class BuildIndexRequest(BaseModel):
    parsed_filename: str | None = Field(default=None, description="Parsed text file name under data/parsed")
    parsed_path: str | None = Field(default=None, description="Optional parsed path from upload response")
    collection_name: str | None = Field(default=None, description="Optional Chroma collection name")
    reset_collection: bool = Field(
        default=True,
        description="Delete same-name collection before indexing to avoid duplicated chunks",
    )
    chunk_size: int = Field(default=500, ge=100, le=2000)
    chunk_overlap: int = Field(default=100, ge=0, le=500)


class BuildIndexResponse(BaseModel):
    message: str
    parsed_filename: str
    collection_name: str
    chunk_count: int
    vectorstore_dir: str
