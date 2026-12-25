
from app.rag.vector_store import load_index, search_index

DOCUMENT_ID = "ce155af0fb1cae77"

index, chunks = load_index(DOCUMENT_ID)

print("=" * 60)
print("FAISS INDEX INSPECTION")
print("=" * 60)

print("Total vectors:", index.ntotal)
print("Total chunks:", len(chunks))

print("\nAPPROACHES CHUNK IN FAISS METADATA")
print("-" * 60)

for chunk in chunks:
    if chunk["section"].lower() == "approaches":
        print("Chunk ID:", chunk["chunk_id"])
        print(chunk["text"])

print("\nSEARCHING FOR LEARNING TYPES")
print("-" * 60)

results = search_index(
    index=index,
    chunks=chunks,
    query="What are the three main learning paradigms in machine learning?",
    top_k=10
)

for result in results:
    print("\nSection:", result["section"])
    print("Similarity:", result["similarity_score"])
    print("Text:", result["text"][:500])
