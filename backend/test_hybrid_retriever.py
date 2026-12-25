
from app.rag.vector_store import load_index
from app.rag.hybrid_retriever import hybrid_search

DOCUMENT_ID = "ce155af0fb1cae77"

QUESTION = (
    "According to the Approaches section, "
    "what are the three broad categories of machine learning?"
)


def main():
    print("=" * 60)
    print("WEBRAG - HYBRID RETRIEVAL TEST")
    print("=" * 60)

    print("\nLoading FAISS index...")

    index, chunks = load_index(DOCUMENT_ID)

    print("Total chunks:", len(chunks))

    print("\nRunning hybrid retrieval...")

    results = hybrid_search(
        index=index,
        chunks=chunks,
        query=QUESTION,
        top_k=10,
        dense_top_k=20,
        bm25_top_k=20
    )

    print("\nHYBRID SEARCH RESULTS")
    print("-" * 60)

    for rank, chunk in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Section:", chunk.get("section"))
        print("Chunk ID:", chunk.get("chunk_id"))
        print("RRF Score:", round(chunk.get("rrf_score", 0), 6))
        print("Dense Rank:", chunk.get("dense_rank"))
        print("BM25 Rank:", chunk.get("bm25_rank"))
        print("Retrieval Methods:", chunk.get("retrieval_methods"))
        print("Text:", chunk.get("text", "")[:350])

    print("\n" + "=" * 60)
    print("HYBRID RETRIEVAL TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
