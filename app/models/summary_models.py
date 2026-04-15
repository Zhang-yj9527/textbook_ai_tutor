from pydantic import BaseModel, Field


class ChapterSummaryRequest(BaseModel):
    parsed_filename: str = Field(..., description="Parsed text file name under data/parsed")
    chapter_hint: str | None = Field(
        default=None,
        description="Optional chapter hint, e.g. '第一章' or 'Chapter 1'",
    )
    max_summary_words: int = Field(default=220, ge=80, le=500)


class ChapterSummaryResponse(BaseModel):
    message: str
    parsed_filename: str
    chapter_hint: str | None = None
    used_text_length: int
    summary: str
