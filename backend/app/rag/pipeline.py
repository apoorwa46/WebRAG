
from app.rag.vector_store import load_index
from app.rag.hybrid_retriever import hybrid_search
from app.rag.context_builder import build_context
from app.rag.llm_service import generate_answer


def ask_document(
    document_id: str,
    question: str,
    top_k: int = 10,
    max_context_chars: int = 12000
) -> dict:
    """
    Execute the complete RAG pipeline for a saved document.
    """

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # STEP 1: Load the saved FAISS index and chunks
    print("Step 1: Loading FAISS index...")

    index, chunks = load_index(document_id)

    # STEP 2: Retrieve relevant chunks
    print("Step 2: Searching for relevant chunks...")

    retrieved_chunks = hybrid_search(
        index=index,
        chunks=chunks,
        query=question,
        top_k=top_k,
        dense_top_k=20,
        bm25_top_k=20
    )

    if not retrieved_chunks:
        return {
            "answer": (
                "I couldn't find that information in the "
                "provided website content."
            ),
            "sources": [],
            "retrieved_chunks": []
        }

    print(f"Retrieved {len(retrieved_chunks)} chunks.")

    # STEP 3: Build context and source metadata
    print("Step 3: Building context...")

    context_data = build_context(
        retrieved_chunks,
        max_context_chars=max_context_chars
    )
    print("\n" + "=" * 60)
    print("CONTEXT SENT TO LLM")
    print("=" * 60)

    print(context_data["context"])

    print("\n" + "=" * 60)

    context = context_data["context"]
    sources = context_data["sources"]

    # STEP 4: Generate an answer using Qwen
    print("Step 4: Generating answer with Qwen...")

    answer = generate_answer(
        question=question,
        context=context
    )

    # STEP 5: Return answer and source information
    print("Step 5: Preparing final response...")

    return {
        "document_id": document_id,
        "question": question,
        "answer": answer,
        "sources": sources,
        "retrieved_chunks": retrieved_chunks
    }
