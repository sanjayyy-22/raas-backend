import chromadb
from chromadb.config import Settings as ChromaSettings
from core.config import settings as app_settings


_client: chromadb.PersistentClient | None = None


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=app_settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_collection_name(user_id: str, pack_id: str) -> str:
    """Each user+pack combination gets its own isolated collection."""
    # Chroma collection names must be 3-63 chars, alphanumeric + hyphens
    safe = f"u{user_id[:8]}-p{pack_id[:8]}".replace("-", "x")
    return safe


def store_chunks(
    user_id: str,
    pack_id: str,
    doc_id: str,
    chunks: list[str],
    embeddings: list[list[float]],
    source: str,
):
    client = get_chroma_client()
    col_name = get_collection_name(user_id, pack_id)
    collection = client.get_or_create_collection(col_name)

    ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "user_id": user_id,
            "pack_id": pack_id,
            "doc_id": doc_id,
            "source": source,
            "chunk_index": i,
        }
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def retrieve_chunks(
    user_id: str,
    pack_id: str,
    query_embedding: list[float],
    top_k: int = 5,
) -> list[dict]:
    client = get_chroma_client()
    col_name = get_collection_name(user_id, pack_id)

    try:
        collection = client.get_collection(col_name)
    except Exception:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        chunks.append(
            {
                "text": doc,
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            }
        )
    return chunks


def delete_document_chunks(user_id: str, pack_id: str, doc_id: str):
    client = get_chroma_client()
    col_name = get_collection_name(user_id, pack_id)
    try:
        collection = client.get_collection(col_name)
        collection.delete(where={"doc_id": doc_id})
    except Exception:
        pass
