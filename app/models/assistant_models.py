from typing import Any, Literal

from pydantic import BaseModel, Field


class AssistantRunRequest(BaseModel):
    task_type: Literal["qa", "summary", "outline"]
    collection_name: str | None = Field(default=None, description="Required for qa task")
    parsed_filename: str | None = Field(default=None, description="Required for summary/outline task")
    question: str | None = Field(default=None, description="Required for qa task")
    chapter_hint: str | None = Field(default=None, description="Optional for summary/outline task")
    top_k: int = Field(default=4, ge=1, le=10)
    max_summary_words: int = Field(default=220, ge=80, le=500)
    max_outline_words: int = Field(default=260, ge=100, le=700)


class AssistantRunResponse(BaseModel):
    message: str
    task_type: str
    result: dict[str, Any]
