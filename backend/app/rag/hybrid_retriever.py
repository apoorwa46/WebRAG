
import re
from rank_bm25 import BM25Okapi

from app.rag.vector_store import search_index


def tokenize(text: str) -> list[str]:
    """
    Convert text into lowercase tokens.
    Keeps alphanumeric terms and technical terms containing underscores.
    """
    return re.findall(r"\b[\w]+\b", text.lower())


def bm25_search(
    chunks: list[dict],
    query: str,
    top_k: int = 10
) -> list[dict]:
    """
    Retrieve chunks using BM25 keyword matching.
    """

    if not chunks or not query.strip():
        return []

    tokenized_corpus = [
        tokenize(chunk.get("text", ""))
        for chunk in chunks
    ]

    # Ignore empty documents while retaining their original positions.
    valid_positions = [
        i for i, tokens in enumerate(tokenized_corpus) if tokens
    ]

    if not valid_positions:
        return []

    valid_corpus = [tokenized_corpus[i] for i in valid_positions]

    bm25 = BM25Okapi(valid_corpus)
    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    ranked_positions = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    results = []

    for rank, position in enumerate(ranked_positions, start=1):
        original_position = valid_positions[position]

        result = chunks[original_position].copy()
        result["bm25_score"] = float(scores[position])
        result["bm25_rank"] = rank

        results.append(result)

    return results


def hybrid_search(
    index,
    chunks: list[dict],
    query: str,
    top_k: int = 5,
    dense_top_k: int = 20,
    bm25_top_k: int = 20,
    rrf_k: int = 60
) -> list[dict]:
    """
    Combine FAISS dense retrieval and BM25 keyword retrieval
    using Reciprocal Rank Fusion (RRF).
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k < 1 or dense_top_k < 1 or bm25_top_k < 1:
        raise ValueError("Retrieval limits must be positive.")

    if rrf_k < 1:
        raise ValueError("rrf_k must be positive.")

    if not chunks:
        return []

    # 1. Dense retrieval using existing FAISS implementation.
    dense_results = search_index(
        index=index,
        chunks=chunks,
        query=query,
        top_k=dense_top_k
    )

    # 2. Sparse keyword retrieval using BM25.
    sparse_results = bm25_search(
        chunks=chunks,
        query=query,
        top_k=bm25_top_k
    )

    # 3. Reciprocal Rank Fusion.
    fused_results = {}

    for rank, chunk in enumerate(dense_results, start=1):
        chunk_id = chunk["chunk_id"]

        if chunk_id not in fused_results:
            fused_results[chunk_id] = chunk.copy()
            fused_results[chunk_id]["rrf_score"] = 0.0
            fused_results[chunk_id]["dense_rank"] = None
            fused_results[chunk_id]["bm25_rank"] = None
            fused_results[chunk_id]["retrieval_methods"] = []

        fused_results[chunk_id]["rrf_score"] += (
            1.0 / (rrf_k + rank)
        )

        fused_results[chunk_id]["dense_rank"] = rank

        if "dense" not in fused_results[chunk_id]["retrieval_methods"]:
            fused_results[chunk_id]["retrieval_methods"].append("dense")

    for rank, chunk in enumerate(sparse_results, start=1):
        chunk_id = chunk["chunk_id"]

        if chunk_id not in fused_results:
            fused_results[chunk_id] = chunk.copy()
            fused_results[chunk_id]["rrf_score"] = 0.0
            fused_results[chunk_id]["dense_rank"] = None
            fused_results[chunk_id]["bm25_rank"] = None
            fused_results[chunk_id]["retrieval_methods"] = []

        fused_results[chunk_id]["rrf_score"] += (
            1.0 / (rrf_k + rank)
        )

        fused_results[chunk_id]["bm25_rank"] = rank
        fused_results[chunk_id]["bm25_score"] = chunk["bm25_score"]

        if "bm25" not in fused_results[chunk_id]["retrieval_methods"]:
            fused_results[chunk_id]["retrieval_methods"].append("bm25")

    # 4. Sort by combined RRF score.
    results = sorted(
        fused_results.values(),
        key=lambda chunk: chunk["rrf_score"],
        reverse=True
    )

    return results[:top_k]
