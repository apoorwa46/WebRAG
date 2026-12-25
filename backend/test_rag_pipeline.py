
from app.rag.pipeline import ask_document

DOCUMENT_ID = "ce155af0fb1cae77"

# question = "How do computers learn from data?"
# question = "What are the different types of machine learning?"
question = "According to the Approaches section, what are the three broad categories of machine learning?"

print("=" * 60)
print("WEBRAG - COMPLETE RAG PIPELINE")
print("=" * 60)

result = ask_document(
    document_id=DOCUMENT_ID,
    question=question,
    top_k=10
)

print("\n" + "=" * 60)
print("RETRIEVED CHUNK CONTENT")
print("=" * 60)

for chunk in result["retrieved_chunks"]:
    print(f"\nSection: {chunk['section']}")
    print(f"Similarity: {chunk['similarity_score']}")
    print("-" * 40)
    print(chunk["text"])

print("\n" + "=" * 60)
print("FINAL ANSWER")
print("=" * 60)

print(result["answer"])

print("\n" + "=" * 60)
print("SOURCE INFORMATION")
print("=" * 60)

for source in result["sources"]:
    print(f"\nSource: {source['source_label']}")
    print(f"Title: {source['document_title']}")
    print(f"Section: {source['section']}")
    print(f"URL: {source['source_url']}")
    print(f"Chunk ID: {source['chunk_id']}")
    print(f"Similarity: {source['similarity_score']}")

print("\n" + "=" * 60)
print("PIPELINE TEST COMPLETED")
print("=" * 60)
