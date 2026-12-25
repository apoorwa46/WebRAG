
from app.rag.embeddings import (
    generate_embeddings,
    generate_query_embedding
)

texts = [
    "Machine learning enables computers to learn from data.",
    "Deep learning uses neural networks with multiple layers.",
    "The capital of France is Paris."
]

print("Generating document embeddings...")

embeddings = generate_embeddings(texts)

print("\n========== EMBEDDING TEST ==========")

print("Number of sentences:", len(texts))
print("Embedding shape:", embeddings.shape)
print("First vector dimensions:", len(embeddings[0]))
print("First five values:", embeddings[0][:5])

query = "How do computers learn from data?"

print("\nGenerating query embedding...")

query_embedding = generate_query_embedding(query)

print("Query embedding shape:", query_embedding.shape)

print("\nEmbedding test successful!")
