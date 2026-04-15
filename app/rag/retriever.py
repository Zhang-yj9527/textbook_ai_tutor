from langchain_community.vectorstores import Chroma

from app.core.config import settings
from app.rag.embedding_provider import build_local_embeddings


def retrieve_top_k_chunks(collection_name: str, query: str, top_k: int) -> list[dict]:
    settings.vectorstore_dir.mkdir(parents=True, exist_ok=True)
    embeddings = build_local_embeddings()

    try:
        vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=str(settings.vectorstore_dir),
        )
        rows = vectorstore.similarity_search_with_score(query=query, k=top_k)
    except Exception as exc:
        raise ValueError(f"Failed to retrieve from collection '{collection_name}': {exc}") from exc

    results: list[dict] = []
    for doc, score in rows:
        # Chroma returns distance-like values; smaller means more relevant.
        distance = float(score)
        similarity = 1.0 / (1.0 + distance)
        results.append(
            {
                "content": doc.page_content,
                "distance": distance,
                "similarity": similarity,
                "source_file": doc.metadata.get("source_file"),
                "chunk_index": doc.metadata.get("chunk_index"),
            }
        )
    return results
