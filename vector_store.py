import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Lightweight, fast, free — great for local use
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def build_index(chunks: list[dict]) -> tuple[faiss.Index, list[dict]]:
    """
    Build a FAISS index from a list of chunk dicts.
    Returns (index, chunks) — keep both together.
    """
    model = get_model()
    texts = [c["text"] for c in chunks]

    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    embeddings = np.array(embeddings, dtype="float32")

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # Inner product = cosine sim (with normalised vectors)
    index.add(embeddings)

    return index, chunks


def search(query: str, index: faiss.Index, chunks: list[dict], top_k: int = 5) -> list[dict]:
    """
    Search the index for the most relevant chunks.
    Returns top_k chunk dicts with an added 'score' field.
    """
    model = get_model()
    query_vec = model.encode([query], normalize_embeddings=True)
    query_vec = np.array(query_vec, dtype="float32")

    scores, indices = index.search(query_vec, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        chunk = chunks[idx].copy()
        chunk["score"] = float(score)
        results.append(chunk)

    return results
