
from app.rag.storage import load_document

DOCUMENT_ID = "ce155af0fb1cae77"

document = load_document(DOCUMENT_ID)

if not document:
    raise FileNotFoundError("Saved document not found.")

print("=" * 60)
print("INSPECTING SAVED WIKIPEDIA DOCUMENT")
print("=" * 60)

# Inspect the Approaches section
print("\nAPPROACHES SECTION")
print("-" * 60)

for section in document["sections"]:
    if "approach" in section["heading"].lower():
        print("Heading:", section["heading"])
        print(section["text"])

# Find chunks containing learning category names
print("\nCHUNKS CONTAINING LEARNING CATEGORY NAMES")
print("-" * 60)

keywords = [
    "supervised learning",
    "unsupervised learning",
    "semi-supervised learning"
]

for chunk in document["chunks"]:
    text = chunk["text"].lower()

    if any(keyword in text for keyword in keywords):
        print("\nSection:", chunk["section"])
        print("Chunk ID:", chunk["chunk_id"])
        print(chunk["text"])

print("\nDOCUMENT INSPECTION COMPLETED")
