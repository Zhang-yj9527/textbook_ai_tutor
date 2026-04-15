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

    start = max(0, idx)
    end = min(len(text), idx + 12000)
    return text[start:end]


def build_review_outline(
    parsed_file_path: Path,
    chapter_hint: str | None,
    max_outline_words: int,
    max_input_chars: int = 20000,
) -> tuple[str, int]:
    if not parsed_file_path.exists():
        raise ValueError(f"Parsed file not found: {parsed_file_path.name}")

    raw_text = parsed_file_path.read_text(encoding="utf-8").strip()
    if not raw_text:
        raise ValueError("Parsed file is empty")

    selected = _pick_chapter_text(raw_text, chapter_hint)
    selected = selected[:max_input_chars]

    prompt_text = (
        "你是教材学习助手，请基于教材内容生成复习提纲，不要编造。"
        "请按以下结构输出：\n"
        "1) 核心概念清单\n"
        "2) 易混点对比\n"
        "3) 建议复习顺序\n"
        "4) 自测问题（3题）\n"
        f"总字数不超过{max_outline_words}字。\n\n"
        f"教材内容：\n{selected}"
    )

    model = build_chat_model()
    response = model.invoke(prompt_text)
    outline = response.content if isinstance(response.content, str) else str(response.content)
    return outline, len(selected)
