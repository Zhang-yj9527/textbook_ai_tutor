from app.rag.llm_provider import build_chat_model
from app.rag.retriever import retrieve_top_k_chunks


def _build_context(chunks: list[dict]) -> str:
    lines: list[str] = []
    for idx, row in enumerate(chunks, start=1):
        source_file = row.get("source_file") or "unknown"
        chunk_index = row.get("chunk_index")
        marker = f"{source_file}#chunk_{chunk_index if chunk_index is not None else 'na'}"
        content = (row.get("content") or "").strip()
        lines.append(f"[{idx}] source={marker}\n{content}")
    return "\n\n".join(lines)


def answer_question(collection_name: str, question: str, top_k: int) -> tuple[str, list[dict], list[dict]]:
    chunks = retrieve_top_k_chunks(collection_name=collection_name, query=question, top_k=top_k)
    if not chunks:
        raise ValueError("No related chunks retrieved. Build index first or adjust query/top_k.")

    context = _build_context(chunks)
    model = build_chat_model()
    prompt_text = (
        "你是教材学习助手。请严格基于提供的教材片段回答，不要编造。"
        "如果证据不足，请明确说'教材片段不足，无法确定'。"
        "回答要简洁清晰，并在关键结论后附上来源标记，例如[source_file#chunk_index]。\n\n"
        f"问题：{question}\n\n"
        f"教材片段：\n{context}\n\n"
        "请用中文回答。"
    )
    response = model.invoke(prompt_text)

    answer_text = response.content if isinstance(response.content, str) else str(response.content)
    citations = [
        {
            "source_file": row.get("source_file"),
            "chunk_index": row.get("chunk_index"),
            "distance": float(row.get("distance", 0.0)),
            "similarity": float(row.get("similarity", 0.0)),
        }
        for row in chunks
    ]

    return answer_text, chunks, citations
