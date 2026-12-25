
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model once, not for every request.
model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts: list[str]):
    """
    Convert a list of text strings into
    384-dimensional numerical vectors.
    """

    if not texts:
        raise ValueError("Text list cannot be empty.")

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("Every item must be a non-empty string.")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings


def generate_query_embedding(query: str):
    """
    Generate an embedding for a user's question.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    embedding = model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embedding

