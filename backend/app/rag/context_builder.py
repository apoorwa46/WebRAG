
def build_context(
    retrieved_chunks: list,
    max_context_chars: int = 12000
) -> dict:
    """
    Format retrieved chunks into LLM-ready context.

    Returns:
        {
            "context": formatted text,
            "sources": source metadata
        }
    """

    if not retrieved_chunks:
        return {
            "context": "",
            "sources": []
        }

    if max_context_chars <= 0:
        raise ValueError("max_context_chars must be positive.")

    context_parts = []
    sources = []
    current_length = 0

    for chunk in retrieved_chunks:

        source_number = len(sources) + 1
        source_label = f"S{source_number}"

        source_header = (
            f"[{source_label}] "
            f"Document: {chunk['document_title']}\n"
            f"Section: {chunk['section']}\n"
            f"URL: {chunk['source_url']}\n"
            f"Content:\n"
        )

        source_block = source_header + chunk["text"] + "\n"

        # Don't exceed the context character limit.
        remaining = max_context_chars - current_length

        if remaining <= len(source_header):
            break

        if len(source_block) > remaining:
            available_text_length = remaining - len(source_header)

            if available_text_length <= 0:
                break

            source_block = (
                source_header
                + chunk["text"][:available_text_length]
            )

        context_parts.append(source_block)

        sources.append({
            "source_label": source_label,
            "document_id": chunk["document_id"],
            "chunk_id": chunk["chunk_id"],
            "document_title": chunk["document_title"],
            "section": chunk["section"],
            "source_url": chunk["source_url"],
            "similarity_score": chunk.get("similarity_score")
        })

        current_length += len(source_block)

        if current_length >= max_context_chars:
            break

    return {
        "context": "\n".join(context_parts),
        "sources": sources
    }
