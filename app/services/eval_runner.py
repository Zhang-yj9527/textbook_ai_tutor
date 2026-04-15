from app.models.eval_models import EvalCase, EvalCaseResult
from app.rag.qa_service import answer_question
from app.rag.retriever import retrieve_top_k_chunks


def _keyword_hit(text: str, keywords: list[str]) -> bool:
    if not keywords:
        return True
    return any(keyword in text for keyword in keywords)


def run_eval_cases(
    collection_name: str,
    cases: list[EvalCase],
    top_k: int,
    run_qa: bool,
) -> tuple[list[EvalCaseResult], float, float | None]:
    results: list[EvalCaseResult] = []
    retrieval_hits = 0
    answer_hits = 0

    for case in cases:
        chunks = retrieve_top_k_chunks(collection_name=collection_name, query=case.question, top_k=top_k)
        retrieved_text = "\n".join((row.get("content") or "") for row in chunks)
        retrieval_hit = _keyword_hit(retrieved_text, case.expected_retrieval_keywords)
        retrieval_hits += int(retrieval_hit)

        answer_hit: bool | None = None
        answer_preview: str | None = None

        if run_qa:
            answer, _, _ = answer_question(collection_name=collection_name, question=case.question, top_k=top_k)
            answer_preview = answer[:220]
            answer_keywords = case.expected_answer_keywords or case.expected_retrieval_keywords
            answer_hit = _keyword_hit(answer, answer_keywords)
            answer_hits += int(bool(answer_hit))

        results.append(
            EvalCaseResult(
                question=case.question,
                retrieval_hit=retrieval_hit,
                answer_hit=answer_hit,
                retrieved_count=len(chunks),
                retrieved_preview=retrieved_text[:220],
                answer_preview=answer_preview,
            )
        )

    total = len(cases)
    retrieval_hit_rate = (retrieval_hits / total) if total else 0.0
    answer_hit_rate = (answer_hits / total) if (total and run_qa) else None
    return results, retrieval_hit_rate, answer_hit_rate
