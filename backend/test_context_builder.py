
from app.rag.storage import (
    load_document,
    generate_document_id
)

from app.rag.vector_store import (
    load_index,
    search_index
)

from app.rag.context_builder import build_context


URL = "https://en.wikipedia.org/wiki/Machine_learning"

try:

    print("Loading document and FAISS index...")

    document_id = generate_document_id(URL)

    document = load_document(document_id)

    if document is None:
        raise FileNotFoundError("Saved document not found.")

    index, chunks = load_index(document_id)

    query = "How do computers learn from data?"

    print("\nUSER QUESTION:", query)

    print("\nRetrieving relevant chunks...")

    retrieved_chunks = search_index(
        index=index,
        chunks=chunks,
        query=query,
        top_k=3
    )

    print("RETRIEVED CHUNKS:", len(retrieved_chunks))

    print("\nBuilding context...")

    result = build_context(
        retrieved_chunks,
        max_context_chars=12000
    )

    print("\n========== GENERATED CONTEXT ==========")
    print(result["context"])

    print("\n========== SOURCE METADATA ==========")

    for source in result["sources"]:
        print("\nSOURCE:", source["source_label"])
        print("SECTION:", source["section"])
        print("CHUNK ID:", source["chunk_id"])
        print("URL:", source["source_url"])
        print("SIMILARITY:", source["similarity_score"])

    print("\n========== CONTEXT SUMMARY ==========")
    print("TOTAL SOURCES:", len(result["sources"]))
    print("CONTEXT CHARACTERS:", len(result["context"]))

    print("\nCONTEXT BUILDER TEST SUCCESSFUL!")

except Exception as error:
    print("\nCONTEXT BUILDER TEST FAILED:", error)
