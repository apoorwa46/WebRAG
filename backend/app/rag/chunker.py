
from uuid import uuid4


def create_chunks(
    scraped_document: dict,
    document_id: str = None,
    chunk_size: int = 500,
    overlap: int = 100
) -> list:
    """
    Divide a scraped document into section-aware chunks.

    Each chunk preserves:
    - Document ID
    - Chunk ID
    - Source URL
    - Section heading
    - Chunk text
    - Word count
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    if not scraped_document.get("sections"):
        raise ValueError("Document contains no sections.")

    document_id = document_id or str(uuid4())

    chunks = []
    chunk_number = 1

    step_size = chunk_size - overlap

    for section in scraped_document["sections"]:

        heading = section["heading"]
        text = section["text"].strip()

        if not text:
            continue

        words = text.split()

        # Sliding-window chunking
        for start in range(0, len(words), step_size):

            end = min(start + chunk_size, len(words))

            chunk_words = words[start:end]

            chunk_text = " ".join(chunk_words)

            if not chunk_text.strip():
                continue

            chunk = {
                "document_id": document_id,
                "chunk_id": f"{document_id}_chunk_{chunk_number:04d}",
                "source_url": scraped_document["source_url"],
                "document_title": scraped_document["title"],
                "section": heading,
                "text": chunk_text,
                "word_count": len(chunk_words)
            }

            chunks.append(chunk)
            chunk_number += 1

            # Stop after reaching the end of this section
            if end == len(words):
                break

    return chunks
