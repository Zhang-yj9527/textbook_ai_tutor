from pathlib import Path
import re

from app.rag.llm_provider import build_chat_model


def _pick_chapter_text(text: str, chapter_hint: str | None) -> str:
    if not chapter_hint:
        return text

    # Support multi-term hints like "第一章、第二章" by checking each token.
    terms = [t.strip() for t in re.split(r"[，,、;；\s]+", chapter_hint) if t.strip()]
    if not terms:
        return text

    idx = -1
    for term in terms:
        term_idx = text.find(term)
        if term_idx != -1 and (idx == -1 or term_idx < idx):
            idx = term_idx
    if idx == -1:
        return text

    # Take a local window around the matched chapter heading for stable first version.
    start = max(0, idx)
    end = min(len(text), idx + 12000)
    return text[start:end]


def build_chapter_summary(
    parsed_file_path: Path,
    chapter_hint: str | None,
    max_summary_words: int,
    max_input_chars: int = 20000,
) -> tuple[str, int]:
    if not parsed_file_path.exists():
        raise ValueError(f"Parsed file not found: {parsed_file_path.name}")

    raw_text = parsed_file_path.read_text(encoding="utf-8").strip()
    if not raw_text:
        raise ValueError("Parsed file is empty")

    selected = _pick_chapter_text(raw_text, chapter_hint)
    selected = selected[:max_input_chars]

    model = build_chat_model()
    prompt_text = (
        "你是教材学习助手。请基于给定教材内容生成结构化摘要，不要编造。"
        "请输出三部分：1) 本章核心概念 2) 重点结论 3) 易混点提醒。\n\n"
        f"请将以下教材内容总结为不超过{max_summary_words}字：\n\n{selected}"
    )
    response = model.invoke(prompt_text)
    summary = response.content if isinstance(response.content, str) else str(response.content)
    return summary, len(selected)
