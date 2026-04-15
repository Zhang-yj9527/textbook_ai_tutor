from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    question: str = Field(..., min_length=1)
    expected_retrieval_keywords: list[str] = Field(default_factory=list)
    expected_answer_keywords: list[str] = Field(default_factory=list)


class EvalRunRequest(BaseModel):
    collection_name: str
    top_k: int = Field(default=4, ge=1, le=10)
    run_qa: bool = Field(default=False)
    cases: list[EvalCase] = Field(default_factory=list)


class EvalCaseResult(BaseModel):
    question: str
    retrieval_hit: bool
    answer_hit: bool | None = None
    retrieved_count: int
    retrieved_preview: str
    answer_preview: str | None = None


class EvalRunResponse(BaseModel):
    message: str
    collection_name: str
    total_cases: int
    retrieval_hit_rate: float
    answer_hit_rate: float | None = None
    results: list[EvalCaseResult]
