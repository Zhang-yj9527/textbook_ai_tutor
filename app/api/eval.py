from fastapi import APIRouter, HTTPException

from app.models.eval_models import EvalCase, EvalRunRequest, EvalRunResponse
from app.services.eval_runner import run_eval_cases

router = APIRouter(prefix="/textbook/eval", tags=["evaluation"])


@router.post("/run", response_model=EvalRunResponse)
def run_evaluation(payload: EvalRunRequest) -> EvalRunResponse:
    cases = payload.cases
    if not cases:
        # Default starter case for quick smoke test.
        cases = [
            EvalCase(
                question="第一章主要讲了什么？",
                expected_retrieval_keywords=["关系模型"],
                expected_answer_keywords=["关系模型"],
            )
        ]

    try:
        results, retrieval_hit_rate, answer_hit_rate = run_eval_cases(
            collection_name=payload.collection_name,
            cases=cases,
            top_k=payload.top_k,
            run_qa=payload.run_qa,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"evaluation failed: {exc}") from exc

    return EvalRunResponse(
        message="evaluation success",
        collection_name=payload.collection_name,
        total_cases=len(cases),
        retrieval_hit_rate=retrieval_hit_rate,
        answer_hit_rate=answer_hit_rate,
        results=results,
    )
