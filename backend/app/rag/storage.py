
import json
import hashlib
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


# Project storage directory
STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "documents"

STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def canonicalize_url(url: str) -> str:
    """
    Normalize a URL so minor URL differences
    don't create duplicate documents.
    """

    parsed = urlsplit(url.strip())

    scheme = "https"
    hostname = (parsed.hostname or "").lower()
    path = parsed.path.rstrip("/")

    return urlunsplit((
        scheme,
        hostname,
        path,
        parsed.query,
        ""
    ))


def generate_document_id(url: str) -> str:
    """
    Generate a stable document ID from its URL.
    The same URL will always produce the same ID.
    """

    canonical_url = canonicalize_url(url)

    return hashlib.sha256(
        canonical_url.encode("utf-8")
    ).hexdigest()[:16]


def save_document(scraped_document: dict, chunks: list) -> str:
    """
    Save the scraped document and its chunks
    together in a JSON file.
    """

    document_id = generate_document_id(
        scraped_document["source_url"]
    )

    data = {
        "document_id": document_id,
        "title": scraped_document["title"],
        "source_url": scraped_document["source_url"],
        "sections": scraped_document["sections"],
        "links": scraped_document["links"],
        "full_text": scraped_document["full_text"],
        "chunks": chunks
    }

    file_path = STORAGE_DIR / f"{document_id}.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return document_id


def load_document(document_id: str) -> dict | None:
    """
    Load a previously saved document.
    Returns None if it does not exist.
    """

    file_path = STORAGE_DIR / f"{document_id}.json"

    if not file_path.exists():
        return None

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def document_exists(url: str) -> bool:
    """
    Check whether a URL has already been stored.
    """

    document_id = generate_document_id(url)

    file_path = STORAGE_DIR / f"{document_id}.json"

    return file_path.exists()
