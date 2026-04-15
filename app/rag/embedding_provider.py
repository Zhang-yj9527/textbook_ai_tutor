from functools import lru_cache
from pathlib import Path

from langchain_community.embeddings import HuggingFaceBgeEmbeddings

from app.core.config import settings


@lru_cache(maxsize=1)
def build_local_embeddings() -> HuggingFaceBgeEmbeddings:
    model_dir = Path(settings.embedding_local_model_dir)
    if not model_dir.is_absolute():
        model_dir = (Path.cwd() / model_dir).resolve()

    if not model_dir.exists():
        raise ValueError(
            f"Local embedding model dir not found: {model_dir}. "
            "Set EMBEDDING_LOCAL_MODEL_DIR in .env correctly."
        )

    encode_kwargs = {"normalize_embeddings": True}
    model_kwargs = {"device": "cpu"}
    return HuggingFaceBgeEmbeddings(
        model_name=str(model_dir),
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs,
    )
