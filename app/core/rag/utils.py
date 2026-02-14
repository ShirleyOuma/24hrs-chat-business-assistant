from app.core.rag.embeddings import local_embeddings as _embeddings
from app.core.rag.vector_store import store

def retrieve_context(query: str, language: str, top_k=3) -> str:
    query_embedding = _embeddings.embed([query])[0]
    results = store.search(query_embedding, top_k)

    # Filter by language
    filtered = [
        r["text"] for r in results if r["language"] == language
    ]

    return "\n".join(filtered[:top_k])


def build_rag_query(intent: str, slots: dict) -> str:
    slot_text = ", ".join(f"{k}: {v}" for k, v in slots.items())
    return f"{intent} — {slot_text}"