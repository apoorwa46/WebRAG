
# import sqlite3
# from pathlib import Path

# DATABASE_DIR = Path(__file__).resolve().parents[2] / "storage"
# DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# DATABASE_PATH = DATABASE_DIR / "webrag.db"


# def get_connection():
#     connection = sqlite3.connect(DATABASE_PATH)
#     connection.row_factory = sqlite3.Row
#     return connection


# def initialize_database():
#     with get_connection() as connection:
#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS documents (
#                 document_id TEXT PRIMARY KEY,
#                 title TEXT NOT NULL,
#                 source_url TEXT NOT NULL UNIQUE,
#                 total_sections INTEGER DEFAULT 0,
#                 total_chunks INTEGER DEFAULT 0,
#                 status TEXT DEFAULT 'completed',
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             )
#         """)

#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS query_history (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 document_id TEXT NOT NULL,
#                 question TEXT NOT NULL,
#                 answer TEXT NOT NULL,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                 FOREIGN KEY (document_id)
#                     REFERENCES documents(document_id)
#                     ON DELETE CASCADE
#             )
#         """)

#         connection.commit()





import json
import sqlite3
from pathlib import Path

DATABASE_DIR = Path(__file__).resolve().parents[2] / "storage"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "webrag.db"
DOCUMENTS_DIR = DATABASE_DIR / "documents"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                source_url TEXT NOT NULL UNIQUE,
                total_sections INTEGER DEFAULT 0,
                total_chunks INTEGER DEFAULT 0,
                status TEXT DEFAULT 'completed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS query_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id)
                    REFERENCES documents(document_id)
                    ON DELETE CASCADE
            )
        """)

        # Import existing JSON documents into SQLite
        for file_path in DOCUMENTS_DIR.glob("*.json"):
            try:
                with file_path.open("r", encoding="utf-8") as file:
                    document = json.load(file)

                connection.execute("""
                    INSERT OR IGNORE INTO documents
                    (document_id, title, source_url, total_sections, total_chunks)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    document["document_id"],
                    document["title"],
                    document["source_url"],
                    len(document.get("sections", [])),
                    len(document.get("chunks", []))
                ))
            except (json.JSONDecodeError, KeyError, OSError):
                continue

        connection.commit()


def insert_document(document_id, title, source_url,
                    total_sections, total_chunks):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO documents
            (document_id, title, source_url, total_sections, total_chunks)
            VALUES (?, ?, ?, ?, ?)
        """, (
            document_id, title, source_url,
            total_sections, total_chunks
        ))


def list_documents():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM documents ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


def get_document_record(document_id):
    with get_connection() as connection:
        row = connection.execute("""
            SELECT * FROM documents WHERE document_id = ?
        """, (document_id,)).fetchone()

    return dict(row) if row else None


def save_query_history(document_id, question, answer):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO query_history
            (document_id, question, answer)
            VALUES (?, ?, ?)
        """, (document_id, question, answer))


def get_query_history(document_id):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM query_history
            WHERE document_id = ?
            ORDER BY created_at DESC
        """, (document_id,)).fetchall()

    return [dict(row) for row in rows]


def delete_document_record(document_id):
    with get_connection() as connection:
        connection.execute("""
            DELETE FROM documents WHERE document_id = ?
        """, (document_id,))
