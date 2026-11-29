# IP-SAKTI Sahayak

IP-SAKTI Sahayak is a multilingual, evidence-led assistant for preliminary questions about intellectual property, Ayurveda, food regulation, and biodiversity/ABS. The repository keeps the Next.js frontend, FastAPI backend, RAG engine, shared corpus, and project documentation together.

> Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination.

## Repository map

- [`frontend/`](frontend/) — Next.js App Router interface.
- [`backend/`](backend/) — FastAPI, application services, PostgreSQL models, RAG engine, and maintenance commands.
- [`backend/app/rag/`](backend/app/rag/) — document ingestion, processing, multilingual embeddings, hybrid retrieval, evidence checks, generation, citations, domain modules, and evaluation helpers.
- [`data/`](data/) — the single source corpus, processed audit files, metadata and evaluation dataset.
- [`docs/`](docs/) — architecture, API, corpus, setup and evaluation notes.
- [`docker-compose.yml`](docker-compose.yml) — one PostgreSQL 16 instance with pgvector.

## Local setup

Requirements: Python 3.11+, Node.js 20+, Docker Desktop, and network access for dependency and model downloads. Gemini is optional at startup but required to generate answers. OCRmyPDF and Tesseract with `eng` and `hin` are required for scanned PDFs.

1. Start the single database from the repository root:

   ```powershell
   Copy-Item .env.example .env
   docker compose up -d postgres
   ```

2. Install backend dependencies and configure `backend/.env` from `backend/.env.example`:

   ```powershell
   cd backend
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

   Set `GEMINI_API_KEY` in `backend/.env` to enable generation. The embedding model downloads on first ingestion/query and requires substantial disk and memory. Model cache is kept outside Git.

3. In another terminal:

   ```powershell
   cd frontend
   Copy-Item .env.example .env.local
   npm install
   npm run dev
   ```

4. Run corpus checks and ingestion from `backend/`:

   ```powershell
   python -m scripts.audit_corpus
   python -m scripts.build_corpus_reports
   python -m scripts.check_database
   python -m scripts.ingest_documents
   ```

5. Open `http://localhost:3000`. FastAPI's OpenAPI page is `http://localhost:8000/docs`.

## Current status

The application structure and main flows are implemented, but the source corpus is not yet ready for legal answering. Text extraction and OCR have not been completed; metadata is unverified; the evaluation CSV is a draft; and the database/model services could not be started in the current environment. The API is designed to abstain when the index is empty or sources remain unverified. See [`docs/corpus/corpus_status.md`](docs/corpus/corpus_status.md) and the generated [`data/processed/audit/corpus_gaps.md`](data/processed/audit/corpus_gaps.md).

No test or evaluation score is claimed unless recorded in the current handoff. See [`docs/development/setup.md`](docs/development/setup.md) for system-specific limitations.

## Documentation

- [System architecture](docs/architecture/system_architecture.md)
- [RAG architecture](docs/architecture/rag_architecture.md)
- [Database schema](docs/architecture/database_schema.md)
- [API contracts](docs/api/api_contracts.md)
- [Document sources](docs/corpus/document_sources.md)
- [MVP feature mapping](docs/corpus/feature_mapping.md)
- [Corpus status](docs/corpus/corpus_status.md)
- [Setup](docs/development/setup.md)
- [Development workflow](docs/development/development_workflow.md)
- [Evaluation methodology](docs/evaluation/evaluation_methodology.md)
- [Project context](PROJECT_CONTEXT.md)
