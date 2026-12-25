
from app.scraper.wikipedia import scrape_wikipedia
from app.rag.chunker import create_chunks


URL = "https://en.wikipedia.org/wiki/Machine_learning"

try:

    print("Scraping Wikipedia article...")

    document = scrape_wikipedia(URL)

    print("Creating chunks...")

    chunks = create_chunks(
        scraped_document=document,
        document_id="machine_learning_001",
        chunk_size=500,
        overlap=100
    )

    print("\n========== CHUNKING SUCCESSFUL ==========")

    print("\nDOCUMENT:", document["title"])

    print("TOTAL SECTIONS:", len(document["sections"]))

    print("TOTAL CHUNKS:", len(chunks))

    print("\nFIRST THREE CHUNKS:")

    for chunk in chunks[:3]:

        print("\nCHUNK ID:", chunk["chunk_id"])
        print("SECTION:", chunk["section"])
        print("WORD COUNT:", chunk["word_count"])
        print("TEXT PREVIEW:")
        print(chunk["text"][:300])

    print("\nAVERAGE WORD COUNT:",
          round(
              sum(c["word_count"] for c in chunks)
              / len(chunks), 2
          )
    )

    print("\nSOURCE URL:", chunks[0]["source_url"])

except Exception as error:

    print("\nCHUNKING FAILED:", error)
