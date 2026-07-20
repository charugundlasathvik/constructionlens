# ConstructionLens Backend Foundation & Document Processing Layer

Welcome to the backend service for **ConstructionLens**, an AI-powered Data Centre EPC Project Intelligence Platform. This repository implements a clean, production-grade architecture using **FastAPI**, **Supabase**, and a robust **Document Processing Layer** with a tokenizer-agnostic recursive chunker.

---

## Folder Structure

The project has been organized following enterprise best practices:

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── routes/                # Endpoint route handlers (e.g., health.py)
│   │       └── router.py              # Main API router aggregating v1 routes
│   │
│   ├── core/
│   │       ├── config.py              # Settings management (Pydantic Settings)
│   │       ├── constants.py           # Application global constants
│   │       ├── exceptions.py          # Custom domain and HTTP exception classes
│   │       └── logging.py             # Centralized application logging setup
│   │
│   ├── db/
│   │       └── supabase.py            # Singleton Supabase client initialization
│   │
│   ├── dependencies/                  # Shared FastAPI dependency injection handlers
│   │
│   ├── middleware/                    # Custom middleware (CORS, tracing, security)
│   │
│   ├── models/                        # DB ORM models (if needed in the future)
│   │
│   ├── schemas/                       # Pydantic schemas for validation (request / response)
│   │       ├── document.py
│   │       ├── query.py
│   │       ├── response.py
│   │       ├── citation.py
│   │       └── common.py
│   │
│   ├── services/                      # Business logic packages by domain/feature
│   │       ├── document/              # Document Processing Layer
│   │       │   ├── parser.py          # Base parser interface
│   │       │   ├── cleaner.py         # Advanced text cleaning pipeline
│   │       │   ├── chunker.py         # Tokenizer-agnostic recursive token chunker
│   │       │   ├── metadata.py        # Metadata generation for chunks
│   │       │   ├── models.py          # Ingestion / chunking models and config
│   │       │   └── service.py         # Pipeline execution coordinator
│   │       ├── embedding/             # Future embedding generation module
│   │       ├── retrieval/             # Future vector retrieval module
│   │       ├── generation/            # Future RAG response generator
│   │       ├── citation/              # Future citation/attribution engine
│   │       └── comparison/            # Future compliance and comparative audit logic
│   │
│   ├── utils/                         # Helper functions and shared utilities
│   │       ├── helpers.py
│   │       ├── file_utils.py
│   │       └── text_utils.py
│   │
│   ├── main.py                        # FastAPI entry point
│
├── tests/                             # Unit and integration tests
├── .env.example                       # Template for local environment vars
├── requirements.txt                   # Project package dependencies
└── README.md                          # Documentation
```

---

## Why Each Folder Exists

- **`app/api/`**: Separates routing from the core business logic. Versioned directories (`v1/`) ensure backward compatibility when changes are made.
- **`app/core/`**: Centralizes cross-cutting concerns. Config loading, global constants, application logging, and core exception handlers are consolidated here to maintain consistency.
- **`app/db/`**: Handles database connections. Keeping connection clients (like Supabase) in a single module prevents redundant connection pooling and guarantees singleton instantiation.
- **`app/dependencies/`**: Holds reusable FastAPI dependencies (authentication guards, service providers). Keeps controller endpoints clean and testable.
- **`app/middleware/`**: Intercepts HTTP requests and responses globally (e.g. for CORS headers, timing requests, request-id propagation).
- **`app/models/`**: Houses direct data model representations (such as SQLAlchemy or SQLModel tables, if used in place of direct Supabase wrappers).
- **`app/schemas/`**: Pydantic validation structures representing contract specifications for inputs and outputs. Ensures clean separation between storage layers and API payloads.
- **`app/services/`**: Exposes modular, feature-oriented business logic. Dividing services by sub-domain (`document`, `embedding`, `retrieval`, `generation`) maintains a high degree of decoupling, so each module can evolve independently.
- **`app/utils/`**: General-purpose stateless helper code (like reading files or formatting dates) that doesn't belong to any specific domain.

---

## How Future RAG Modules Will Plug In

This architecture is built specifically to accommodate RAG progression step-by-step:

1. **Document Ingestion & Parsing**:
   A document is uploaded via a future router, loaded by a class implementing `BaseDocumentParser` (in `services/document/parser.py`), cleaned, and chunked into `DocumentChunk` arrays via `DocumentProcessingService`.
   
2. **Embedding Generation**:
   The output `DocumentChunk` lists from the document service will flow directly to the `EmbeddingService` (under `services/embedding/`). It will call the target LLM provider (or local models) to transform each chunk's text into high-dimensional vectors.
   
3. **Vector Database Storage**:
   The generated embeddings, along with the detailed `ChunkMetadata`, will be uploaded to Supabase using `pgvector`. The metadata stores character start/end coordinates, page numbers, and section headers to keep track of exact document segments.
   
4. **Semantic Retrieval**:
   When a user submits a query, `RetrievalService` (under `services/retrieval/`) will embed the query and execute a cosine similarity search on the Supabase vector table. It retrieves the top matching `DocumentChunk` records.
   
5. **RAG Context Integration**:
   The matched context chunks are fed alongside the user's prompt to `GenerationService` (under `services/generation/`) to build the final response. Because the metadata contains source offsets and document identifiers, the `CitationService` (in `services/citation/`) can parse the response references and verify coordinates to provide reliable inline page/character citations.

---

## Getting Started

1. **Setup Environment**:
   ```bash
   cp .env.example .env
   # Update values in .env
   ```

2. **Install Dependencies**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the App**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Test Endpoints**:
   - Health check: [GET /api/v1/health](http://localhost:8000/api/v1/health)
   - API Info: [GET /](http://localhost:8000/)
