
from app.scraper.wikipedia import scrape_wikipedia
from app.rag.chunker import create_chunks
from app.rag.storage import generate_document_id, save_document
from app.rag.vector_store import build_index, save_index


URL = "https://en.wikipedia.org/wiki/Machine_learning"

print("=" * 60)
print("REBUILDING WEBRAG KNOWLEDGE BASE")
print("=" * 60)

# STEP 1: Scrape the updated Wikipedia article
print("\nStep 1: Scraping Wikipedia...")

scraped_document = scrape_wikipedia(URL)

print("Title:", scraped_document["title"])
print("Sections:", len(scraped_document["sections"]))
print("Characters:", len(scraped_document["full_text"]))

# STEP 2: Generate stable document ID
document_id = generate_document_id(URL)

# STEP 3: Create chunks
print("\nStep 2: Creating chunks...")

chunks = create_chunks(
    scraped_document,
    document_id=document_id,
    chunk_size=500,
    overlap=100
)

print("Total chunks:", len(chunks))

# STEP 4: Save updated document
print("\nStep 3: Saving document...")

saved_id = save_document(
    scraped_document,
    chunks
)

# STEP 5: Generate embeddings and FAISS index
print("\nStep 4: Rebuilding FAISS index...")

index = build_index(chunks)

save_index(
    index,
    document_id,
    chunks
)

print("\n" + "=" * 60)
print("KNOWLEDGE BASE REBUILT SUCCESSFULLY")
print("=" * 60)

print("Document ID:", saved_id)
print("Total chunks:", len(chunks))
print("Total vectors:", index.ntotal)
print("Vector dimensions:", index.d)
