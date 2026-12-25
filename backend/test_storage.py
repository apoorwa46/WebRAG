
from app.scraper.wikipedia import scrape_wikipedia
from app.rag.chunker import create_chunks
from app.rag.storage import (
    save_document,
    load_document,
    document_exists,
    generate_document_id
)

URL = "https://en.wikipedia.org/wiki/Machine_learning"

try:
    print("Checking whether document already exists...")

    if document_exists(URL):
        document_id = generate_document_id(URL)
        print("Document already exists:", document_id)

        saved_document = load_document(document_id)

    else:
        print("Scraping Wikipedia...")

        document = scrape_wikipedia(URL)

        print("Creating chunks...")

        document_id = generate_document_id(URL)

        chunks = create_chunks(
            scraped_document=document,
            document_id=document_id,
            chunk_size=500,
            overlap=100
        )

        print("Saving document...")

        document_id = save_document(document, chunks)

        saved_document = load_document(document_id)

    print("\n========== STORAGE TEST ==========")

    print("DOCUMENT ID:", document_id)
    print("TITLE:", saved_document["title"])
    print("SOURCE:", saved_document["source_url"])
    print("TOTAL SECTIONS:", len(saved_document["sections"]))
    print("TOTAL CHUNKS:", len(saved_document["chunks"]))
    print("TOTAL LINKS:", len(saved_document["links"]))
    print("DOCUMENT ID:", saved_document["document_id"])
    print("CHUNK DOCUMENT ID:", saved_document["chunks"][0]["document_id"])

    print("\nDocument loaded successfully!")

except Exception as error:
    print("STORAGE TEST FAILED:", error)
