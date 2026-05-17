from models.rag_pack import RagPack
from rag.embeddings.factory import get_embedder
from rag.llms.factory import get_llm
from rag.retrievers.vector_store import retrieve_chunks


DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the user's question based only on the "
    "provided context. If the context does not contain enough information to answer "
    "the question, say so clearly. Do not make up information."
)

PROMPT_TEMPLATE = """Context information:
{context}

---
Question: {query}

Answer based only on the context above:"""


def build_context(chunks: list[dict]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk["metadata"].get("source", "unknown")
        parts.append(f"[Source {i}: {source}]\n{chunk['text']}")
    return "\n\n".join(parts)


def run_query(
    user_id: str,
    pack: RagPack,
    query: str,
    top_k: int | None = None,
) -> dict:
    k = top_k or pack.top_k

    # 1. Embed the query
    embedder = get_embedder(pack)
    query_embedding = embedder.embed([query])[0]

    # 2. Retrieve chunks
    chunks = retrieve_chunks(
        user_id=user_id,
        pack_id=pack.id,
        query_embedding=query_embedding,
        top_k=k,
    )

    if not chunks:
        return {
            "answer": "No relevant documents found in this pack. Please upload documents first.",
            "sources": [],
            "pack": pack.name,
            "model": f"{pack.llm_provider}/{pack.llm_model}",
        }

    # 3. Build prompt
    context = build_context(chunks)
    user_prompt = PROMPT_TEMPLATE.format(context=context, query=query)
    system_prompt = pack.system_prompt or DEFAULT_SYSTEM_PROMPT

    # 4. Generate
    llm = get_llm(pack)
    answer = llm.generate(system=system_prompt, user=user_prompt)

    sources = [
        {
            "source": c["metadata"].get("source"),
            "chunk_index": c["metadata"].get("chunk_index"),
            "distance": round(c["distance"], 4),
        }
        for c in chunks
    ]

    return {
        "answer": answer,
        "sources": sources,
        "pack": pack.name,
        "model": f"{pack.llm_provider}/{pack.llm_model}",
    }
