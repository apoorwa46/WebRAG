
from app.rag.storage import (
    load_document,
    generate_document_id
)

from app.rag.vector_store import (
    build_index,
    save_index,
    load_index,
    search_index,
    INDEX_DIR
)


URL = "https://en.wikipedia.org/wiki/Machine_learning"

try:

    print("Loading saved document...")

    document_id = generate_document_id(URL)
    document = load_document(document_id)

    if document is None:
        raise FileNotFoundError(
            "Document not found. Run test_storage.py first."
        )

    chunks = document["chunks"]

    print("DOCUMENT:", document["title"])
    print("TOTAL CHUNKS:", len(chunks))

    index_path = INDEX_DIR / f"{document_id}.faiss"
    metadata_path = INDEX_DIR / f"{document_id}_metadata.json"

    if index_path.exists() and metadata_path.exists():

        print("\nLoading existing FAISS index...")

        index, stored_chunks = load_index(document_id)

    else:

        print("\nBuilding FAISS index...")

        index = build_index(chunks)

        save_index(index, document_id, chunks)

        print("\nReloading saved index...")

        index, stored_chunks = load_index(document_id)

    print("\n========== FAISS INDEX ==========")
    print("DOCUMENT ID:", document_id)
    print("TOTAL VECTORS:", index.ntotal)
    print("VECTOR DIMENSION:", index.d)

    query = "How do computers learn from data?"

    print("\nUSER QUESTION:", query)
    print("\nSearching for relevant chunks...")

    results = search_index(
        index=index,
        chunks=stored_chunks,
        query=query,
        top_k=3
    )

    print("\n========== SEARCH RESULTS ==========")

    for position, result in enumerate(results, start=1):

        print(f"\nRESULT {position}")
        print("SECTION:", result["section"])
        print(
            "SIMILARITY SCORE:",
            round(result["similarity_score"], 4)
        )
        print("CHUNK ID:", result["chunk_id"])
        print("TEXT PREVIEW:", result["text"][:300])

    print("\nFAISS TEST SUCCESSFUL!")

except Exception as error:

    print("\nFAISS TEST FAILED:", error)
