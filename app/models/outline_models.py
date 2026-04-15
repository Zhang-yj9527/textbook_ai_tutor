from pydantic import BaseModel, Field


class OutlineRequest(BaseModel):
    parsed_filename: str = Field(..., description="Parsed text file name under data/parsed")
    chapter_hint: str | None = Field(
        default=None,
        description="Optional chapter hint, e.g. '第一章' or 'Chapter 1'",
    )
    max_outline_words: int = Field(default=260, ge=100, le=700)


class OutlineResponse(BaseModel):
    message: str
    parsed_filename: str
    chapter_hint: str | None = None
    used_text_length: int
    outline: str
