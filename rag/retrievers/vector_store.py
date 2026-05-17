"""
Pure-Python vector store using numpy cosine similarity.
No C++ compiler, no Rust, no chromadb required.
Persists to a JSON file on disk — works on any OS out of the box.
"""

import json
import os
import numpy as np
from pathlib import Path
from core.config import settings


def _store_path(user_id: str, pack_id: str) -> Path:
    base = Path(settings.CHROMA_PERSIST_DIR)
    base.mkdir(parents=True, exist_ok=True)
    safe = f"u{user_id[:8]}_p{pack_id[:8]}"
    return base / f"{safe}.json"


def _load(user_id: str, pack_id: str) -> dict:
    p = _store_path(user_id, pack_id)
    if p.exists():
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"ids": [], "documents": [], "embeddings": [], "metadatas": []}


def _save(user_id: str, pack_id: str, store: dict):
    p = _store_path(user_id, pack_id)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False)


def _cosine_similarity(query: list[float], matrix: np.ndarray) -> np.ndarray:
    q = np.array(query, dtype=np.float32)
    q_norm = q / (np.linalg.norm(q) + 1e-10)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-10
    normed = matrix / norms
    return normed @ q_norm


def store_chunks(
    user_id: str,
    pack_id: str,
    doc_id: str,
    chunks: list[str],
    embeddings: list[list[float]],
    source: str,
):
    store = _load(user_id, pack_id)

    # Remove existing chunks for this doc (upsert behaviour)
    indices_to_keep = [i for i, m in enumerate(store["metadatas"]) if m.get("doc_id") != doc_id]
    store["ids"]        = [store["ids"][i]        for i in indices_to_keep]
    store["documents"]  = [store["documents"][i]  for i in indices_to_keep]
    store["embeddings"] = [store["embeddings"][i] for i in indices_to_keep]
    store["metadatas"]  = [store["metadatas"][i]  for i in indices_to_keep]

    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        store["ids"].append(f"{doc_id}_chunk_{i}")
        store["documents"].append(chunk)
        store["embeddings"].append(emb)
        store["metadatas"].append({
            "user_id": user_id,
            "pack_id": pack_id,
            "doc_id": doc_id,
            "source": source,
            "chunk_index": i,
        })

    _save(user_id, pack_id, store)


def retrieve_chunks(
    user_id: str,
    pack_id: str,
    query_embedding: list[float],
    top_k: int = 5,
) -> list[dict]:
    store = _load(user_id, pack_id)
    if not store["embeddings"]:
        return []

    matrix = np.array(store["embeddings"], dtype=np.float32)
    scores = _cosine_similarity(query_embedding, matrix)

    top_k = min(top_k, len(scores))
    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []
    for idx in top_indices:
        results.append({
            "text":     store["documents"][idx],
            "metadata": store["metadatas"][idx],
            "distance": float(1 - scores[idx]),  # convert similarity → distance
        })
    return results


def delete_document_chunks(user_id: str, pack_id: str, doc_id: str):
    store = _load(user_id, pack_id)
    indices = [i for i, m in enumerate(store["metadatas"]) if m.get("doc_id") != doc_id]
    store["ids"]        = [store["ids"][i]        for i in indices]
    store["documents"]  = [store["documents"][i]  for i in indices]
    store["embeddings"] = [store["embeddings"][i] for i in indices]
    store["metadatas"]  = [store["metadatas"][i]  for i in indices]
    _save(user_id, pack_id, store)
