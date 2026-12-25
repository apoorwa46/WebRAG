
import json
from pathlib import Path

import faiss
import numpy as np

from app.rag.embeddings import (
    generate_embeddings,
    generate_query_embedding
)


# Storage location for FAISS indexes
INDEX_DIR = Path(__file__).resolve().parents[2] / "storage" / "vector_indexes"

INDEX_DIR.mkdir(parents=True, exist_ok=True)


def build_index(chunks: list):
    """
    Generate embeddings for chunks and build a FAISS index.
    """

    if not chunks:
        raise ValueError("Cannot build an index without chunks.")

    texts = [chunk["text"] for chunk in chunks]

    print("Generating embeddings for document chunks...")

    embeddings = generate_embeddings(texts)

    # FAISS expects float32 NumPy arrays
    embeddings = np.asarray(embeddings, dtype=np.float32)

    # Inner product on normalized vectors = cosine similarity
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    print("FAISS index created successfully.")

    return index


def save_index(index, document_id: str, chunks: list):
    """
    Save the FAISS index and corresponding chunk metadata.
    """

    index_path = INDEX_DIR / f"{document_id}.faiss"
    metadata_path = INDEX_DIR / f"{document_id}_metadata.json"

    faiss.write_index(index, str(index_path))

    metadata = {
        "document_id": document_id,
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "dimension": index.d,
        "total_vectors": index.ntotal,
        "chunks": chunks
    }

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=4)

    print("FAISS index and metadata saved.")


def load_index(document_id: str):
    """
    Load a saved FAISS index and its chunk metadata.
    """

    index_path = INDEX_DIR / f"{document_id}.faiss"
    metadata_path = INDEX_DIR / f"{document_id}_metadata.json"

    if not index_path.exists() or not metadata_path.exists():
        raise FileNotFoundError(
            f"No saved FAISS index found for {document_id}"
        )

    index = faiss.read_index(str(index_path))

    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    chunks = metadata["chunks"]

    # Protect against index/metadata mismatches
    if index.ntotal != len(chunks):
        raise ValueError(
            "FAISS vector count does not match stored chunk count."
        )

    if index.d != metadata["dimension"]:
        raise ValueError("FAISS dimension mismatch.")

    return index, chunks


def search_index(index, chunks: list, query: str, top_k: int = 5):
    """
    Find the most relevant chunks for a user query.
    """

    if not chunks:
        raise ValueError("No chunks available for searching.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    # Convert the question into a vector
    query_embedding = generate_query_embedding(query)

    query_embedding = np.asarray(
        [query_embedding],
        dtype=np.float32
    )

    # Search only as many results as the index contains
    result_count = min(top_k, index.ntotal)

    scores, indices = index.search(query_embedding, result_count)

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        result = chunks[int(idx)].copy()

        result["similarity_score"] = float(score)

        results.append(result)

    return results
