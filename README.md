# WebRAG — Local AI-Powered Document Question Answering

A full-stack Retrieval-Augmented Generation (RAG) application that transforms web documents into searchable knowledge bases and answers natural-language questions using locally hosted Large Language Models.

WebRAG combines semantic search, keyword-based retrieval, and Large Language Models to generate context-aware answers with source citations — without depending on paid LLM APIs.

---

## 1. Project Overview

WebRAG allows users to:

- Ingest Wikipedia articles through their URLs.
- Extract and clean webpage content.
- Divide documents into overlapping, section-aware chunks.
- Generate vector embeddings using Sentence Transformers.
- Store and search document vectors using FAISS.
- Combine dense and sparse retrieval using hybrid search.
- Ask natural-language questions about indexed documents.
- Generate answers using a locally hosted Qwen2.5 model.
- View source citations supporting generated answers.
- Manage documents and access previous query history.

**Key objective:** Build a complete RAG system from scratch, understanding and implementing its core components rather than relying on a prebuilt RAG chain.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Styling | CSS |
| API communication | Axios |
| Backend | Python, FastAPI |
| Web scraping | Requests, BeautifulSoup, lxml |
| Text processing | Custom section-aware chunking |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | FAISS |
| Sparse retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion (RRF) |
| LLM | Qwen2.5 3B |
| Local model runtime | Ollama |
| Metadata database | SQLite |
| Document storage | JSON |
| API testing | Swagger UI |

## 3. System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D[Wikipedia Scraper]
    D --> E[Text Cleaning]
    E --> F[Section-aware Chunking]
    F --> G[Sentence Transformer Embeddings]
    G --> H[FAISS Vector Index]

    F --> I[JSON Document Storage]
    C --> J[SQLite Database]

    B --> K[User Question]
    K --> C
    C --> L[Hybrid Retrieval]
    L --> H
    L --> M[BM25 Search]
    H --> N[Reciprocal Rank Fusion]
    M --> N

    N --> O[Context Builder]
    O --> P[Ollama - Qwen2.5 3B]
    P --> Q[Generated Answer]
    Q --> R[Source Citations]
    R --> B
```

## 4. RAG Pipeline

### Document Ingestion

When a user submits a Wikipedia URL, the following pipeline executes:

1. **URL Validation:** Validates the submitted Wikipedia article URL.
2. **Web Scraping:** Downloads and extracts article content using Requests and BeautifulSoup.
3. **Text Cleaning:** Removes unnecessary HTML elements and extracts meaningful content.
4. **Chunking:** Divides content into section-aware chunks.
5. **Embedding Generation:** Converts chunks into numerical vectors using Sentence Transformers.
6. **Vector Indexing:** Stores embeddings in a FAISS index.
7. **Document Storage:** Saves document content and chunk metadata in JSON.
8. **Metadata Storage:** Records document information in SQLite.

### Chunking Strategy

WebRAG uses custom word-based, section-aware chunking.

- Chunk size: 500 words.
- Overlap: 100 words.
- Each chunk maintains its document ID, chunk ID, source URL, title, section and word count.

### Hybrid Retrieval

WebRAG combines two retrieval approaches:

**Dense Retrieval — FAISS**

- Uses Sentence Transformer embeddings.
- Captures semantic similarity between queries and document chunks.
- Uses normalized embeddings with FAISS inner-product search.

**Sparse Retrieval — BM25**

- Performs keyword-based retrieval.
- Helps identify chunks containing important query terms.

**Reciprocal Rank Fusion (RRF)**

Combines rankings from both retrieval methods.

The RRF score is calculated as:

\[
RRF(d)=\sum_{r \in R}\frac{1}{k+rank_r(d)}
\]

Where:

- \(d\) represents a retrieved document chunk.
- \(R\) represents the retrieval methods.
- \(rank_r(d)\) represents the chunk's rank in a retrieval method.
- \(k\) is the ranking constant, configured as 60.

This improves retrieval by combining semantic relevance and keyword matching.

### Answer Generation

1. Retrieve the most relevant chunks.
2. Build a context containing source labels.
3. Pass the question and retrieved context to Qwen2.5.
4. Generate an answer grounded in the retrieved context.
5. Return the answer and associated source metadata.

## 5. Features

### Dashboard
- View total indexed documents.
- View total chunks.
- See recent documents.
- Access different application sections.

### Document Ingestion
- Submit Wikipedia article URLs.
- Automatically scrape and process content.
- Generate embeddings and FAISS indexes.
- Prevent duplicate document ingestion.

### Document Library
- Browse indexed documents.
- Search documents.
- View document details.
- Delete documents and their associated vector indexes.

### RAG Chat
- Ask questions about individual documents.
- Receive LLM-generated answers.
- View source citations.
- Open the original source webpage.

### Query History
- Store previous questions and answers.
- Retrieve document-specific query history.

## 6. Project Structure

```text
WebRAG/
│
├── backend/
│   ├── app/
│   │   ├── scraper/
│   │   │   └── wikipedia.py
│   │   │
│   │   ├── rag/
│   │   │   ├── chunker.py
│   │   │   ├── storage.py
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   ├── context_builder.py
│   │   │   ├── llm_service.py
│   │   │   ├── pipeline.py
│   │   │   └── hybrid_retriever.py
│   │   │
│   │   ├── database/
│   │   │   └── db.py
│   │   │
│   │   ├── routes/
│   │   │   └── documents.py
│   │   │
│   │   └── main.py
│   │
│   ├── storage/
│   │   ├── documents/
│   │   ├── vector_indexes/
│   │   └── webrag.db
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── ...
│
├── screenshots/
│
├── .gitignore
└── README.md
```

*The structure above highlights the main application modules. Additional test and configuration files may be present.*

## 7. Getting Started

Follow these instructions to run WebRAG locally on Windows.

### Prerequisites

Install the following:

- Python 3.12
- Node.js and npm
- Git
- Ollama

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd WebRAG
```

### Step 2: Set Up the Backend

Open a terminal in the project directory:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Step 3: Set Up Ollama

Install Ollama from:

https://ollama.com/

Download the Qwen2.5 3B model:

```powershell
ollama pull qwen2.5:3b
```

Make sure Ollama is running:

```powershell
ollama list
```

WebRAG communicates with Ollama through its local API:

```text
http://localhost:11434
```

The Sentence Transformer embedding model is downloaded automatically when first initialized, if it is not already available locally.

### Step 4: Start the Backend

From the backend directory:

```powershell
uvicorn app.main:app --reload
```

The backend runs at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 5: Set Up the Frontend

Open another terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

The frontend runs at:

```text
http://localhost:5173
```

Open the URL in your browser to use WebRAG.

## 8. API Documentation

The backend exposes the following REST API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API homepage |
| GET | `/api/health` | Backend health check |
| POST | `/api/documents/ingest` | Ingest a Wikipedia article |
| GET | `/api/documents/` | List stored documents |
| GET | `/api/documents/{document_id}` | Retrieve document details |
| POST | `/api/documents/{document_id}/ask` | Ask a question |
| GET | `/api/documents/{document_id}/history` | Retrieve query history |
| DELETE | `/api/documents/{document_id}` | Delete a document and its index |

### Example: Ingest a Document

**POST** `/api/documents/ingest`

Request:

```json
{
  "url": "https://en.wikipedia.org/wiki/Deep_learning"
}
```

Example response:

```json
{
  "status": "success",
  "message": "Document ingested successfully.",
  "document_id": "18ac17e18c48da30",
  "title": "Deep learning",
  "source_url": "https://en.wikipedia.org/wiki/Deep_learning",
  "total_sections": 40,
  "total_chunks": 64,
  "total_vectors": 64
}
```

### Example: Ask a Question

**POST** `/api/documents/{document_id}/ask`

Request:

```json
{
  "question": "What is deep learning and how does it work?"
}
```

The API returns the generated answer and associated source metadata.

For interactive API testing, visit:

`http://127.0.0.1:8000/docs`

## 9. Storage Design

WebRAG uses different storage systems for different purposes.

| Storage | Purpose |
|---|---|
| JSON | Original scraped content and chunk metadata |
| FAISS | Document embedding indexes |
| SQLite | Document metadata and query history |
| Ollama | Local LLM inference |

The SQLite database contains:

**documents**
- Document ID
- Title
- Source URL
- Number of sections
- Number of chunks
- Processing status
- Creation timestamp

**query_history**
- Query ID
- Document ID
- Question
- Generated answer
- Creation timestamp

## 10. Running Without Paid APIs

WebRAG is designed as a local-first application.

- Embeddings are generated locally using Sentence Transformers.
- Vector search is performed locally using FAISS.
- Keyword retrieval is performed locally using BM25.
- LLM inference is handled locally through Ollama.
- Document metadata is stored locally using SQLite.
- Original document content is stored locally in JSON.

No paid OpenAI, Gemini or other hosted LLM API is required.

Internet access is required for initial model downloads and fetching supported Wikipedia articles.

## 11. Current Limitations

- Currently supports Wikipedia article ingestion rather than arbitrary websites.
- Requires Ollama and the Qwen2.5 3B model to be available locally.
- Model inference speed depends on local hardware.
- Large documents may require additional memory and processing time.
- No user authentication or multi-user access control is implemented.
- Public deployment is not currently configured.

## 12. Future Improvements

Potential improvements include:

- General website ingestion.
- Support for PDF and other document formats.
- Multi-document question answering.
- Improved citation validation.
- Retrieval and answer-quality evaluation.
- User authentication and authorization.
- More advanced retrieval and reranking.
- Docker Compose support.
- Deployment and production monitoring.

## 13. Screenshots

Application screenshots will be added here.

| Dashboard | Document Ingestion |
|---|---|
| `screenshots/dashboard.png` | `screenshots/ingestion.png` |

| RAG Chat | Document Library |
|---|---|
| `screenshots/chat.png` | `screenshots/document-library.png` |

## 14. Demo Video

Project demonstration video:

**[Add YouTube or other demo video link here]**

## 15. Author

**[Your Name]**

GitHub: [Your GitHub Profile](https://github.com/apoorwa46)

---

*WebRAG is an educational and personal portfolio project developed to explore Retrieval-Augmented Generation, hybrid information retrieval, local LLM inference and full-stack application development.*