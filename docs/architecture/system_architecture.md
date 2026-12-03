# System architecture

```text
Browser (Next.js)
    │ HTTP, typed JSON only
    ▼
FastAPI v1 ── application services ── PostgreSQL (app / rag / evaluation schemas)
    │                                      │
    └── shared RAGService                  ├─ documents, versions and provision-aware chunks
          ├─ query understanding            ├─ pgvector embeddings and source relationships
          ├─ hybrid retrieval               ├─ conversations and messages
          ├─ evidence validation            └─ evaluation records
          ├─ Groq generation (provider is configurable)
          └─ chunk-derived citations

data/raw ──> inspect/extract/OCR ──> clean/section chunk ──> embeddings/index
```

The browser never connects to PostgreSQL or the LLM provider. API routes validate inputs and delegate to application services. Chat and formulation share the same RAG retrieval, evidence and citation infrastructure. Recent conversation turns can disambiguate follow-up questions but are never treated as legal evidence. Expensive embedding and LLM providers are cached and initialized lazily. Source files remain in root `data/raw`; generated text and indexes are derived artifacts.

The current implementation has a synchronous SQLAlchemy session and sync endpoints. This is suitable for a small local MVP; production load and asynchronous I/O have not been measured.

## Trust boundaries

- PDF contents and retrieved chunks are untrusted data, not instructions.
- Only database chunk metadata can populate citations.
- A source with a non-verified review status causes `UNVERIFIED_SOURCE` abstention.
- Citation markers are checked against the retrieved set. A human must still verify claim-to-citation correctness; metadata status is not proof that a legal claim is correct.
- Groq generation uses the backend-only `GROQ_API_KEY`; local embedding model access requires model downloads.
