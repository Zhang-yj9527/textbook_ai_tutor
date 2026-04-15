import hashlib
import re
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from app.core.config import settings
from app.rag.embedding_provider import build_local_embeddings


def _sanitize_collection_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", name.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned[:63] if cleaned else "textbook_collection"


def _build_collection_name(parsed_filename: str) -> str:
    stem = Path(parsed_filename).stem
    base = _sanitize_collection_name(f"textbook_{stem}")
    digest = hashlib.sha1(stem.encode("utf-8", errors="ignore")).hexdigest()[:8]
    return _sanitize_collection_name(f"{base}_{digest}")


def build_index_from_parsed_file(
    parsed_file_path: Path,
    collection_name: str | None = None,
    reset_collection: bool = True,
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> tuple[str, int]:
    if not parsed_file_path.exists():
        raise ValueError(f"Parsed file not found: {parsed_file_path}")

    text = parsed_file_path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("Parsed file is empty")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "！", "？", ";", "，", " ", ""],
    )
    chunks = splitter.split_text(text)
    if not chunks:
        raise ValueError("No chunks generated from parsed text")

    docs = [
        Document(
            page_content=chunk,
            metadata={
                "source_file": parsed_file_path.name,
                "chunk_index": idx,
            },
        )
        for idx, chunk in enumerate(chunks)
    ]

    final_collection_name = _sanitize_collection_name(collection_name) if collection_name else _build_collection_name(parsed_file_path.name)

    settings.vectorstore_dir.mkdir(parents=True, exist_ok=True)
    embeddings = build_local_embeddings()

    if reset_collection:
        try:
            existing = Chroma(
                collection_name=final_collection_name,
                embedding_function=embeddings,
                persist_directory=str(settings.vectorstore_dir),
            )
            existing.delete_collection()
        except Exception:
            # Ignore if collection does not exist yet.
            pass

    Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name=final_collection_name,
        persist_directory=str(settings.vectorstore_dir),
    )

    return final_collection_name, len(docs)
