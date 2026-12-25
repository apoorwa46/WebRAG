

from app.database.db import (
    insert_document,
    list_documents as db_list_documents,
    get_document_record,
    save_query_history,
    get_query_history,
    delete_document_record
)


from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
import requests

from pydantic import BaseModel, HttpUrl
from app.rag.storage import load_document, STORAGE_DIR
from app.rag.vector_store import INDEX_DIR
from app.rag.pipeline import ask_document

from app.scraper.wikipedia import (
    scrape_wikipedia,
    validate_wikipedia_url
)
from app.rag.chunker import create_chunks
from app.rag.storage import (
    generate_document_id,
    document_exists,
    save_document
)
from app.rag.vector_store import build_index, save_index


router = APIRouter(prefix="/api/documents", tags=["Documents"])


class IngestRequest(BaseModel):
    url: HttpUrl


@router.post("/ingest")
def ingest_document(request: IngestRequest):

    url = str(request.url)

    # 1. Validate URL
    if not validate_wikipedia_url(url):
        raise HTTPException(
            status_code=400,
            detail="Only valid Wikipedia article URLs are supported."
        )

    # 2. Check for duplicates
    if document_exists(url):
        raise HTTPException(
            status_code=409,
            detail="This document has already been added."
        )

    try:
        # 3. Scrape webpage
        scraped_document = scrape_wikipedia(url)

        # 4. Generate document ID
        document_id = generate_document_id(url)

        # 5. Create chunks
        chunks = create_chunks(
            scraped_document,
            document_id=document_id
        )

        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="No content could be converted into chunks."
            )

        # 6. Generate embeddings and build FAISS index
        index = build_index(chunks)

        # 7. Save index and document
        save_index(index, document_id, chunks)
        save_document(scraped_document, chunks)

        insert_document(
            document_id=document_id,
            title=scraped_document["title"],
            source_url=url,
            total_sections=len(scraped_document["sections"]),
            total_chunks=len(chunks)
        )

        return {
            "status": "success",
            "message": "Document ingested successfully.",
            "document_id": document_id,
            "title": scraped_document["title"],
            "source_url": url,
            "total_sections": len(scraped_document["sections"]),
            "total_chunks": len(chunks),
            "total_vectors": index.ntotal
        }

    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to retrieve webpage: {str(exc)}"
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    
class QuestionRequest(BaseModel):
    question: str


# GET: List all stored documents
@router.get("/")
def list_documents():
    documents = db_list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }
# def list_documents():
#     documents = []

#     for file_path in STORAGE_DIR.glob("*.json"):
#         document = load_document(file_path.stem)

#         if document:
#             documents.append({
#                 "document_id": document["document_id"],
#                 "title": document["title"],
#                 "source_url": document["source_url"],
#                 "total_chunks": len(document.get("chunks", []))
#             })

#     return {
#         "total_documents": len(documents),
#         "documents": documents
#     }


# GET: Retrieve document details
@router.get("/{document_id}")
def get_document(document_id: str):
    document = load_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document["document_id"],
        "title": document["title"],
        "source_url": document["source_url"],
        "total_sections": len(document.get("sections", [])),
        "total_chunks": len(document.get("chunks", [])),
        "sections": [
            section["heading"]
            for section in document.get("sections", [])
        ]
    }


# POST: Ask a question about a document
@router.post("/{document_id}/ask")
def ask_question(document_id: str, request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        result = ask_document(
            document_id=document_id,
            question=request.question,
            top_k=5
        )
        save_query_history(
            document_id=document_id,
            question=request.question,
            answer=result["answer"]
        )

        return {
            "document_id": document_id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Document index not found."
        )


# DELETE: Remove a document and its vector index
@router.delete("/{document_id}")
def delete_document(document_id: str):

    document_path = STORAGE_DIR / f"{document_id}.json"

    if not document_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    document_path.unlink()

    index_path = INDEX_DIR / f"{document_id}.faiss"
    metadata_path = INDEX_DIR / f"{document_id}_metadata.json"

    if index_path.exists():
        index_path.unlink()

    if metadata_path.exists():
        metadata_path.unlink()

    delete_document_record(document_id)

    return {
        "status": "success",
        "message": "Document and vector index deleted.",
        "document_id": document_id
    }


@router.get("/{document_id}/history")
def document_history(document_id: str):
    if not get_document_record(document_id):
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document_id,
        "history": get_query_history(document_id)
    }




