# WebRAG — Project State & Development Roadmap

**Last Updated:** December 1, 2026  
**Project Status:** Core RAG pipeline implemented; retrieval optimization in progress.

---

## 1. Project Overview

WebRAG is a web application that allows users to submit informational webpage URLs, extract and process their content, build individual knowledge bases, and ask questions grounded in the submitted content.

The system uses locally hosted embedding models, FAISS vector search, and a locally hosted LLM through Ollama.

### Main objectives

- Accept webpage URLs and extract their content.
- Convert extracted content into manageable chunks.
- Generate embeddings locally.
- Store and retrieve document embeddings using FAISS.
- Answer questions using retrieved context.
- Provide source citations for generated answers.
- Maintain document and query history.
- Support multiple documents and reusable knowledge bases.
- Keep the entire project free, using local models and open-source tools.

---

## 2. Technology Stack

| Component | Technology | Status |
|---|---|---|
| Backend | Python, FastAPI | FastAPI development pending |
| Frontend | React, Vite | Pending |
| Web scraping | Requests, BeautifulSoup, lxml | Implemented |
| Chunking | Custom Python implementation | Implemented |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 | Implemented |
| Vector database | FAISS CPU | Implemented |
| Keyword retrieval | rank-bm25 | Installed; integration pending |
| LLM | Qwen 2.5 3B through Ollama | Implemented |
| Database | SQLite | Pending |
| Persistence | JSON files and FAISS indexes | Implemented |
| Authentication | JWT / user authentication | Pending |

---

## 3. Completed Development Steps

### Module 1 — Wikipedia Scraper
**Status: COMPLETE**

File: `app/scraper/wikipedia.py`

- URL validation for Wikipedia URLs.
- HTTP requests with a custom User-Agent.
- HTML parsing using BeautifulSoup and lxml.
- Extraction of page title, headings, paragraphs and list items.
- Removal of unwanted HTML elements.
- Extraction of internal links.
- Text cleaning and whitespace normalization.
- Correct extraction of learning paradigms from the Machine Learning article.

### Module 2 — Text Chunking
**Status: COMPLETE**

File: `app/rag/chunker.py`

- Implemented custom word-based chunking.
- Chunk size: 500 words.
- Chunk overlap: 100 words.
- Section-aware chunk generation.
- Document metadata attached to every chunk.
- Stable chunk IDs associated with document IDs.

### Module 3 — Document Storage
**Status: COMPLETE**

File: `app/rag/storage.py`

- JSON-based document persistence.
- Stable document IDs generated using SHA-256.
- URL canonicalization.
- Save and load document functionality.
- Document existence checks.
- Chunks stored alongside document information.

### Module 4 — Embedding Generation
**Status: COMPLETE**

File: `app/rag/embeddings.py`

- Integrated Sentence Transformers.
- Model: `sentence-transformers/all-MiniLM-L6-v2`.
- Generated 384-dimensional embeddings.
- Implemented query embedding generation.
- Normalized vectors for cosine-similarity-style retrieval.

### Module 5 — FAISS Vector Store
**Status: COMPLETE**

File: `app/rag/vector_store.py`

- Implemented FAISS IndexFlatIP.
- Normalized embeddings used for similarity search.
- Index persistence using `.faiss` files.
- Chunk metadata persistence using JSON.
- Index loading and validation.
- Top-K semantic retrieval implemented.

Current test knowledge base:

- Document: Machine Learning Wikipedia article.
- Document ID: `ce155af0fb1cae77`.
- Indexed vectors: 79.
- Embedding dimensions: 384.

### Module 6 — Context Builder
**Status: COMPLETE**

File: `app/rag/context_builder.py`

- Formats retrieved chunks into LLM-readable context.
- Assigns source labels such as `[S1]`, `[S2]`, etc.
- Includes document title, section and source URL.
- Generates source metadata for the final response.
- Context size configurable through `max_context_chars`.

### Module 7 — Local LLM Integration
**Status: COMPLETE**

File: `app/rag/llm_service.py`

- Integrated Ollama API.
- Model: `qwen2.5:3b`.
- Local endpoint: `http://localhost:11434`.
- Implemented system and user prompts.
- Context-grounded answering instructions.
- Refusal when information is unavailable in the supplied context.
- Error handling for connection failures, timeouts and HTTP errors.
- Tested grounded answers and unrelated questions.

### Module 8 — Complete RAG Pipeline
**Status: IMPLEMENTED AND TESTED**

File: `app/rag/pipeline.py`

Implemented workflow:

1. Load FAISS index.
2. Retrieve relevant chunks.
3. Construct source-labelled context.
4. Send context and question to Qwen.
5. Generate an answer.
6. Return answer, source metadata and retrieved chunks.

Test file: `test_rag_pipeline.py`

Successfully tested:

- Question answering using the Machine Learning knowledge base.
- Retrieval of relevant sections.
- Source-labelled context generation.
- Correct identification of supervised learning, unsupervised learning and reinforcement learning.
- Refusal when evidence is not available in retrieved context.

Recent successful test used `top_k=10`.

### Development Environment
**Status: WORKING**

- OS: Windows 11.
- Python virtual environment: `backend/venv`.
- Project location: `E:\Work\Personal Projects\WebRAG`.
- Ollama installed and working.
- Qwen 2.5 3B downloaded and tested.
- Local Ollama API verified.
- `sentence-transformers` installed.
- `faiss-cpu` installed.
- `rank-bm25==0.2.2` installed.
- pip upgraded to 26.3.
- Virtual environment path issue caused by moving the project from D: to E: resolved.

---

## 4. Current Development Stage

### Module 9 — Hybrid Retrieval
**Status: NOT IMPLEMENTED — NEXT TASK**

Dependency installed: `rank-bm25`.

Planned implementation:

- Create `app/rag/hybrid_retriever.py`.
- Implement BM25 keyword-based retrieval.
- Reuse existing FAISS dense retrieval.
- Combine dense and sparse rankings using Reciprocal Rank Fusion (RRF).
- Remove duplicate chunks.
- Return ranked chunks with useful retrieval metadata.
- Integrate hybrid retrieval into `pipeline.py`.
- Compare dense-only and hybrid retrieval.

Important: Preserve the existing `vector_store.py` implementation. Hybrid retrieval should initially be a separate module.

---

## 5. Remaining Development Roadmap

### Phase 1 — Improve RAG Quality

1. Implement hybrid retrieval using FAISS and BM25.
2. Integrate Reciprocal Rank Fusion.
3. Evaluate retrieval quality using multiple test questions.
4. Implement citation validation.
5. Improve refusal handling for unsupported questions.
6. Add retrieval thresholds, with proper evaluation rather than assuming similarity scores are probabilities.
7. Test hallucination resistance and answer grounding.
8. Add configurable retrieval parameters.

### Phase 2 — Backend API Development

1. Set up FastAPI application.
2. Create document upload/URL ingestion endpoints.
3. Create document listing and retrieval endpoints.
4. Create question-answering endpoint.
5. Implement request and response validation using Pydantic.
6. Add background processing for document ingestion.
7. Implement error handling and logging.
8. Add API documentation using Swagger/OpenAPI.
9. Add support for multiple documents and knowledge bases.

### Phase 3 — Database and Persistence

1. Integrate SQLite.
2. Design database schema.
3. Store user information.
4. Store document metadata.
5. Store knowledge base information.
6. Store question and answer history.
7. Track document processing status.
8. Connect database records with JSON documents and FAISS indexes.
9. Implement persistent history and retrieval.

### Phase 4 — React Frontend

1. Set up React with Vite.
2. Design dashboard.
3. Build URL submission interface.
4. Display document ingestion status.
5. Build document/knowledge-base listing.
6. Implement chat interface.
7. Display answers with citations.
8. Allow users to inspect retrieved sources.
9. Implement conversation history.
10. Add loading states and error handling.

### Phase 5 — Authentication and Multi-user Support

1. Implement registration and login.
2. Password hashing.
3. JWT authentication.
4. User-specific document access.
5. User-specific knowledge bases.
6. Protect API endpoints.
7. Ensure users cannot access other users' documents.

### Phase 6 — General Website Support

1. Extend scraping beyond Wikipedia.
2. Implement general webpage extraction.
3. Handle different HTML structures.
4. Handle JavaScript-rendered pages where necessary.
5. Add duplicate URL detection.
6. Add scraping timeouts and retry mechanisms.
7. Implement rate limiting and appropriate robots.txt/website policy checks.
8. Add SSRF and redirect protections.
9. Preserve source attribution and citations.

### Phase 7 — Testing and Evaluation

1. Unit tests for individual modules.
2. Integration tests for the complete pipeline.
3. API endpoint testing.
4. Retrieval evaluation dataset.
5. Compare dense retrieval against hybrid retrieval.
6. Measure Precision@K, Recall@K and MRR.
7. Evaluate answer relevance and faithfulness.
8. Test unanswerable questions.
9. Test large documents and multiple knowledge bases.
10. Test performance and memory consumption.

### Phase 8 — Production Readiness

1. Improve project structure and configuration management.
2. Add structured logging.
3. Add robust exception handling.
4. Dockerize backend and frontend.
5. Add environment configuration.
6. Optimize model loading and resource usage.
7. Improve UI/UX.
8. Write comprehensive README.
9. Create architecture diagrams.
10. Prepare project demonstration and resume documentation.

---

## 6. Current Project Structure

```text
WebRAG/
│
├── PROJECT_STATE.md
│
└── backend/
    ├── app/
    │   ├── scraper/
    │   │   └── wikipedia.py
    │   │
    │   ├── rag/
    │   │   ├── chunker.py
    │   │   ├── storage.py
    │   │   ├── embeddings.py
    │   │   ├── vector_store.py
    │   │   ├── context_builder.py
    │   │   ├── llm_service.py
    │   │   ├── pipeline.py
    │   │   └── hybrid_retriever.py  # To be created
    │   │
    │   ├── database/
    │   ├── routes/
    │   └── main.py
    │
    ├── storage/
    │   ├── documents/
    │   └── vector_indexes/
    │
    ├── tests/
    │
    ├── test_scraper.py
    ├── test_chunker.py
    ├── test_storage.py
    ├── test_embeddings.py
    ├── test_vector_store.py
    ├── test_context_builder.py
    ├── test_llm_service.py
    ├── test_rag_pipeline.py
    ├── rebuild_document.py
    ├── inspect_document.py
    ├── inspect_index.py
    │
    └── requirements.txt
```

*Note: This is the planned/currently discussed structure. Verify files locally before treating every listed file as present.*

---

## 7. Important Development Decisions

- Entire project must use free and open-source tools.
- LLM inference must run locally through Ollama.
- Embeddings must run locally.
- No paid OpenAI API or other paid model API.
- Build the RAG pipeline manually to understand the underlying concepts.
- Keep FAISS as the initial vector store.
- Use SQLite for application persistence.
- Keep modules separate and independently testable.
- Do not replace working modules without testing the replacement.
- Prioritize retrieval quality, grounded answers and citation correctness.

---

## 8. Immediate Next Steps

**Current task: Module 9 — Hybrid Retrieval**

1. Create `app/rag/hybrid_retriever.py`.
2. Implement BM25 retrieval.
3. Combine BM25 with FAISS dense retrieval.
4. Implement Reciprocal Rank Fusion.
5. Write independent hybrid retrieval tests.
6. Integrate into the RAG pipeline.
7. Compare retrieval results against the current dense-only implementation.

**Current working directory:**

```powershell
E:\Work\Personal Projects\WebRAG\backend
```

**Activate virtual environment if needed:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Installed BM25 dependency:**

```powershell
pip install rank-bm25
```

---

## 9. Progress Summary

| Area | Status |
|---|---|
| Scraping | Complete |
| Chunking | Complete |
| Document storage | Complete |
| Embeddings | Complete |
| FAISS indexing | Complete |
| Context construction | Complete |
| Local LLM integration | Complete |
| End-to-end RAG pipeline | Implemented and tested |
| Hybrid retrieval | Next |
| Citation validation | Pending |
| FastAPI backend | Pending |
| SQLite integration | Pending |
| React frontend | Pending |
| Authentication | Pending |
| General website scraping | Pending |
| Evaluation framework | Pending |
| Docker and deployment | Pending |
| Documentation | Pending |

**Overall status:** Core RAG prototype is operational. The next milestone is improving retrieval reliability before developing the full application.